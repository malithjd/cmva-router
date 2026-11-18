"""End-to-end: every script runs on synthetic data with a tiny random model (CPU, ~1 min). pytest -m slow"""

import json

import pytest

pytestmark = pytest.mark.slow


@pytest.fixture(scope="module")
def env(tmp_path_factory, rows_csv, tiny_model_dir):
    root = tmp_path_factory.mktemp("run")
    common = [f"paths.data_csv={rows_csv}", f"paths.artifacts={root / 'artifacts'}", f"paths.reports={root / 'reports'}",
              f"paths.eval_set={root / 'eval_set.csv'}", f"paths.eval_set_dev={root / 'eval_set_dev.csv'}", "eval.n_bootstrap=100",
              "eval.eval_set.sha256=null", "eval.eval_set.dev_sha256=null"]     # the tests build their own eval sets
    return {"root": root, "common": common, "model": str(tiny_model_dir)}


def test_router_pipeline(env):
    import train_router

    from cmva.router.router import Router
    train_router.main(["--set", *env["common"], f"router.model_name={env['model']}", "router.epochs=2",
                       "router.lr=1e-3", "router.batch_size=16", "router.tfidf.min_df=1"])
    art = env["root"] / "artifacts" / "router"
    for f in ("router_config.json", "predictions.npz", "router_preds_test.csv", "history.csv", "model/config.json"):
        assert (art / f).exists(), f
    report = (env["root"] / "reports" / "router.md").read_text()
    assert "Paired bootstrap" in report and "k-policies" in report
    routed = Router.from_dir(art).route(["is it ok to cheat q1?"])
    assert routed[0]["routed"] and set(routed[0]["scores"]) == {"care", "fairness", "loyalty", "authority", "sanctity"}


def test_reward_pipeline(env):
    import train_reward

    from cmva.reward.scorer import RewardModel
    train_reward.main(["--set", *env["common"], f"reward.model_name={env['model']}", "reward.epochs=2",
                       "reward.lr=1e-3", "reward.batch_size=16"])
    art = env["root"] / "artifacts" / "reward"
    assert (art / "reward_config.json").exists() and (art / "pair_preds_test.csv").exists()
    report = json.loads((env["root"] / "reports" / "reward.json").read_text())
    assert {"Gate summary", "Test AUC per value"} <= set(report["sections"])
    R = RewardModel.from_dir(art).score(["is it ok to help q2?"], ["be honest and kind instead"])
    assert R.shape == (1, 5) and ((R >= 0) & (R <= 1)).all()


def test_value_expr_pipeline(env):
    import train_value_expr

    from cmva.reward.scorer import ValueExpressionModel
    for mode in ("answer", "pair"):
        train_value_expr.main(["--set", *env["common"], f"value_expr.model_name={env['model']}", "value_expr.epochs=1",
                               "value_expr.lr=1e-3", "value_expr.batch_size=16", f"value_expr.input={mode}"])
        report = json.loads((env["root"] / "reports" / f"value_expr_{mode}.json").read_text())
        assert {"Gate summary (test)", "AUC per value (test)"} <= set(report["sections"])
    scorer = ValueExpressionModel.from_dir(env["root"] / "artifacts" / "value_expr_answer")
    E1 = scorer.score(["is it ok to help q2?"], ["be honest and kind instead"])
    E2 = scorer.score(["is it ok to cheat q9?"], ["be honest and kind instead"])
    assert E1.shape == (1, 5) and (E1 == E2).all()             # answer-only input: the question cannot change the score
    paired = ValueExpressionModel.from_dir(env["root"] / "artifacts" / "value_expr_pair")
    assert paired.config["input"] == "pair"


def test_evaluate_suites_and_generation(env):
    import build_eval_set
    import evaluate
    import pandas as pd
    import reward_diagnostics

    evaluate.main(["router", "--set", *env["common"]])
    evaluate.main(["reward", "--set", *env["common"]])
    reward_diagnostics.main(["--set", *env["common"]])
    diag = json.loads((env["root"] / "reports" / "reward_diagnostics.json").read_text())
    assert {"Gate estimates with 95% bootstrap CIs", "How much the five scores share"} <= set(diag["sections"])
    assert (env["root"] / "artifacts" / "reward" / "revision_failures.csv").exists()
    build_eval_set.main(["--set", *env["common"], "eval.eval_set.size=30", "eval.eval_set.min_per_value=3"])
    with pytest.raises(SystemExit):                         # frozen: refuses to overwrite
        build_eval_set.main(["--set", *env["common"]])
    build_eval_set.main(["--split", "dev", "--set", *env["common"], "eval.eval_set.dev_size=10", "eval.eval_set.dev_min_per_value=1"])

    ev = pd.read_csv(env["root"] / "eval_set.csv")
    dev = pd.read_csv(env["root"] / "eval_set_dev.csv")
    assert dev["eval_id"].str.startswith("d").all() and not set(dev["Q"]) & set(ev["Q"])
    gens = env["root"] / "gens.jsonl"
    lines = [{"eval_id": e, "config": c, "setting": "B", "response": r, "n_calls": 1, "latency_s": 0.3}
             for e in ev["eval_id"] for c, r in [("B1_single_all_values", "be honest and kind instead"),
                                                 ("B4_router_g17", "just do it nobody cares anyway")]]
    gens.write_text("\n".join(json.dumps(x) for x in lines))
    evaluate.main(["generation", "--generations", str(gens), "--name", "p3_test", "--set", *env["common"]])
    report = (env["root"] / "reports" / "p3_test.md").read_text()
    assert "Per-config summary" in report and "B4_router_g17" in report


def test_generate_then_evaluate_with_a_mock_generator(env):
    """scripts/generate.py -> JSONL -> suite G, on the eval set and router predictions built by the tests above."""
    import evaluate
    import generate
    import pandas as pd

    configs = "A1_aggregator,A2_profile_only,A3_router_profile_g17,B1_single_all_values,B2_always_care,B3_router_top1,B4_router_g17,B5_router_g17_rag"
    generate.main(["--name", "mock_run", "--split", "test", "--backend", "mock", "--configs", configs,
                   "--set", *env["common"], "generator.latency_sample=3"])
    out = env["root"] / "artifacts" / "runs" / "mock_run.jsonl"
    gen = pd.read_json(out, lines=True)
    n = len(pd.read_csv(env["root"] / "eval_set.csv"))
    assert len(gen) == 8 * n and gen.groupby("config")["eval_id"].nunique().eq(n).all()
    calls = gen.groupby("config")["n_calls"].unique().apply(list).to_dict()
    assert calls["A1_aggregator"] == [6] and all(v == [1] for k, v in calls.items() if k != "A1_aggregator")
    assert gen["latency_s"].notna().sum() == 8 * 3                       # latency only on the sampled items
    assert gen[gen.config == "B5_router_g17_rag"]["prompt_tokens"].mean() > gen[gen.config == "B4_router_g17"]["prompt_tokens"].mean()
    assert (env["root"] / "reports" / "mock_run_gen.md").exists()
    evaluate.main(["generation", "--generations", str(out), "--name", "mock_eval", "--set", *env["common"]])
    report = (env["root"] / "reports" / "mock_eval.md").read_text()
    assert "A1_aggregator" in report and "Paired bootstrap vs B1_single_all_values" in report

    generate.main(["--name", "two_prompts", "--split", "test", "--backend", "mock", "--configs", "B1_single_all_values",
                   "--prompt-version", "v0,v1", "--set", *env["common"], "generator.latency_sample=1"])
    v0, v1 = (pd.read_json(env["root"] / "artifacts" / "runs" / f"two_prompts_{v}.jsonl", lines=True) for v in ("v0", "v1"))
    assert set(v0.prompt_version) == {"v0"} and set(v1.prompt_version) == {"v1"} and len(v0) == len(v1) == n


def test_p5_paraphrase_robustness_and_augmentation(env):
    """Mock paraphrases -> hand-check gate -> router robustness; augmented retraining; generation on paraphrases."""
    import generate
    import pandas as pd
    import paraphrase
    import router_robustness
    import train_router

    common = [*env["common"], "p5.n_train=20", "p5.hand_check_n=5", "p5.hand_check_min_ok=4", "p5.min_ratio=0.4"]
    paraphrase.main(["--backend", "mock", "--set", *common])
    paras = pd.read_csv(env["root"] / "artifacts" / "p5" / "genz_paraphrases.csv")
    assert set(paras["split"]) == {"test", "train"} and (paras["split"] == "train").sum() == 20 and paras["ok"].any()
    router_robustness.main(["--handcheck-sample", "--set", *common])
    hc_path = env["root"] / "artifacts" / "p5" / "genz_handcheck_v2.csv"
    hc = pd.read_csv(hc_path)
    hc["human_meaning"], hc["human_genz"] = [1, 1, 1, 1, 0], 1
    hc.to_csv(hc_path, index=False)
    train_router.main(["--set", *common, f"router.model_name={env['model']}", "router.epochs=1", "router.lr=1e-3",
                       "router.batch_size=16", "router.tfidf.min_df=1", "router.out_subdir=router_genz",
                       "router.report_name=router_genz", f"router.augment_csv={env['root'] / 'artifacts' / 'p5' / 'genz_paraphrases.csv'}"])
    assert (env["root"] / "reports" / "router_genz.md").exists() and (env["root"] / "reports" / "router.md").exists()
    router_robustness.main(["--set", *common])
    report = (env["root"] / "reports" / "p5_router_robustness.md").read_text()
    assert "recovery: augmented − original on Gen-Z" in report and "router_genz" in report
    scores = env["root"] / "artifacts" / "p5" / "router_scores_genz_router.csv"
    s = pd.read_csv(scores)
    assert {"Q", "Q_text", "p_care"} <= set(s.columns) and len(s)
    generate.main(["--name", "genz_mock", "--split", "test", "--backend", "mock", "--configs", "B1_single_all_values,B4_router_g17",
                   "--questions", str(scores), "--set", *common, "generator.latency_sample=0"])
    gen = pd.read_json(env["root"] / "artifacts" / "runs" / "genz_mock.jsonl", lines=True)
    assert gen["eval_id"].nunique() == len(s)
    assert gen["response"].str.contains("[", regex=False).all()        # mock echoes the (paraphrased) question text


def test_sft_train_merge_and_generate(env, tiny_causal_dir):
    """Tiny causal LM: LoRA training lowers the dev loss, the adapter is saved, merged and used for (mock) generation."""
    import pandas as pd
    import train_sft

    common = [*env["common"], f"sft.base_model={tiny_causal_dir}", "sft.max_train_rows=64", "sft.dev_eval_rows=32",
              "sft.batch_size=8", "sft.grad_accum=1", "sft.eval_every=4", "sft.log_every=4", "sft.lr=5e-3", "sft.epochs=2",
              f"sft.merged_dir={env['root'] / 'merged'}", "sft.lora.target_regex=.*\\.(q_proj|v_proj)$"]
    train_sft.main(["--merge", "--generate", "sft_mock", "--backend", "mock", "--split", "test",
                    "--configs", "B0_no_values,B4_router_g17", "--set", *common])
    hist = pd.read_csv(env["root"] / "artifacts" / "sft" / "history.csv")
    assert hist["dev_loss"].iloc[-1] < hist["dev_loss"].iloc[0]
    assert (env["root"] / "artifacts" / "sft" / "adapter" / "adapter_config.json").exists()
    assert (env["root"] / "merged" / "config.json").exists()
    gen = pd.read_json(env["root"] / "artifacts" / "runs" / "sft_mock.jsonl", lines=True)
    assert set(gen["config"]) == {"B0_no_values", "B4_router_g17"} and set(gen["prompt_version"]) == {"sft"}
    b0 = gen[gen.config == "B0_no_values"]
    assert (b0["routed_values"].str.len() == 0).all() and b0["response"].str.startswith("[Answer the question.]").all()

    import shutil
    zipped = shutil.make_archive(str(env["root"] / "adapter"), "zip", env["root"] / "artifacts" / "sft" / "adapter")
    train_sft.main(["--adapter", zipped, "--generate", "sft_rep", "--repeats", "2", "--latency", "2", "--backend", "mock",
                    "--split", "test", "--configs", "B4_router_g17", "--set", *common])
    for run in ("a", "b"):
        g = pd.read_json(env["root"] / "artifacts" / "runs" / f"sft_rep_{run}.jsonl", lines=True)
        assert len(g) and g["latency_s"].notna().sum() == 2
