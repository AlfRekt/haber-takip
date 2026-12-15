"""M10.54: istem düzeltmesi (ölçüm: docs/review/m1054_prompt_eval.md). İstem metninde kalıcı olması gereken kurallar."""
from app.analysis import prompts


def test_prediction_prompt_has_no_mechanism_list_and_argues_one_direction():
    p = prompts.PREDICTION_SYSTEM
    assert "gelir, talep, maliyet" not in p and "revenue, demand, costs" not in p  # model listeyi kopyalıyordu (M10.52)
    assert "argues ONLY for the chosen direction" in p and "ONLY in strongest_counter" in p
    assert "held rates" in p and "Fictional examples" in p  # kaynakta olmayan sonuç yasağı (#916); liste yerine kurgu örnek


def test_interpretation_prompt_does_not_suggest_olasi_and_forbids_intent():
    s = prompts.SYSTEM
    assert "olabilir, olası" not in s and '"olası olarak"' in s
    assert "motive, purpose, cause" in s and "fictional \"Acme\"" in s  # M10.55: niyet yalnız işaretli 'inference' türünde
