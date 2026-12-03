"""Offline functional tests of the API: Gemini is replaced by a stub model."""
import base64, json, os, sys
os.environ.setdefault("GOOGLE_API_KEY", "test-key-not-used")
from fastapi.testclient import TestClient
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.messages import ModelResponse, ToolCallPart, UserPromptPart, SystemPromptPart
from app import main

ANSWER = dict(carbs_g=56, protein_g=5, fat_g=1, estimated_grams=200, title="cooked rice",
              valid_meal=True, meal_description="A bowl of rice.", ingredients=[], meal_insights=[])
seen = {}

def stub(answer=None, error=False):
    def fn(messages, info):
        if error:
            raise RuntimeError("model unavailable")
        for p in messages[0].parts:
            if isinstance(p, SystemPromptPart): seen["system"] = p.content
            if isinstance(p, UserPromptPart): seen["user"] = p.content
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, answer or ANSWER)])
    return FunctionModel(fn)

IMG = base64.b64encode(b"\xff\xd8\xff\xe0" + b"0" * 2000).decode()
img = {"image_base64": IMG, "media_type": "image/jpeg"}
text = {"text": "200 g of rice"}

CASES = [
 ("T1", "Лише текстовий опис", {"content": [text]}, {}, 200),
 ("T2", "Лише фото (base64, JPEG)", {"content": [img]}, {}, 200),
 ("T3", "Фото разом із текстом", {"content": [img, text]}, {}, 200),
 ("T4", "Посилання на зображення", {"content": [{"image_url": "https://example.com/a.jpg"}]}, {}, 200),
 ("T5", "Запит без їжі (valid_meal = false)", {"content": [{"text": "a wooden chair"}]}, {"answer": {**ANSWER, "valid_meal": False}}, 422),
 ("T6", "Відсутнє поле content", {}, {}, 422),
 ("T7", "Непідтримуваний тип зображення (PNG)", {"content": [{"image_base64": IMG, "media_type": "image/png"}]}, {}, 422),
 ("T8", "Порожній список content", {"content": []}, {}, 422),
 ("T9", "Пошкоджений рядок base64", {"content": [{"image_base64": "abc", "media_type": "image/jpeg"}]}, {}, 422),
 ("T10", "Від’ємне значення макронутрієнта від моделі", {"content": [text]}, {"answer": {**ANSWER, "fat_g": -1}}, 502),
 ("T11", "Модель недоступна", {"content": [text]}, {"error": True}, 502),
]

def run():
    out = []
    with TestClient(main.app, raise_server_exceptions=False) as c:
        for code, name, body, kw, expected in CASES:
            seen.clear()
            with_model = stub(**kw)
            main.gemini._gemini = with_model
            r = c.post("/estimate-macros", json=body)
            out.append(dict(id=code, name=name, expected=expected, got=r.status_code, ok=r.status_code == expected,
                            model_called="user" in seen, body=r.text[:300]))
        for code, name, body, lang in [
            ("T12", "Мова: український текст", {"content": [{"text": "борщ зі сметаною"}]}, "Ukrainian"),
            ("T13", "Мова: англійський текст", {"content": [text]}, "English"),
            ("T14", "Мова: запит лише з фото", {"content": [img]}, "Ukrainian")]:
            seen.clear(); main.gemini._gemini = stub()
            r = c.post("/estimate-macros", json=body)
            got = main.pick_response_language(main.MacroEstimateRequest(**body).content)
            in_prompt = got in seen.get("system", "")
            out.append(dict(id=code, name=name, expected=lang, got=got, ok=got == lang and in_prompt and r.status_code == 200))
        main.gemini._gemini = stub()
        j = c.post("/estimate-macros", json={"content": [text]}).json()
        ok = len(j["ingredients"]) == 1 and j["ingredients"][0]["name"] == "Cooked rice" and j["title"] == "Cooked rice"
        out.append(dict(id="T15", name="Модель не повернула інгредієнтів", expected="1 інгредієнт = вся страва", got=len(j["ingredients"]), ok=ok))
        r = c.get("/estimate-macros")
        out.append(dict(id="T16", name="Метод GET замість POST", expected=405, got=r.status_code, ok=r.status_code == 405))
    return out

if __name__ == "__main__":
    res = run()
    for r in res: print(r["id"], r["name"], r["expected"], r["got"], "OK" if r["ok"] else "FAIL", r.get("model_called", ""))
    print(sum(r["ok"] for r in res), "/", len(res))
    json.dump(res, open(os.path.join(os.path.dirname(__file__), "data/test_results.json"), "w"), ensure_ascii=False, indent=1)
