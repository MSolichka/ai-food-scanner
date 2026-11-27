import asyncio, json, sys, time
from pydantic_ai import Agent
from app.agent import _build_gemini_model
from app.model_output import ModelAnswer
from app.prompt import build_system_prompt
from app.settings import config
DISHES = json.load(open(sys.argv[2]))
async def main(out):
    model = _build_gemini_model(config.GOOGLE_API_KEY, config.GOOGLE_MODEL_NAME)
    agent = Agent(model, system_prompt=build_system_prompt("English"), output_type=ModelAnswer)
    rows = []
    for key, text in DISHES:
        for attempt in range(1, 6):
            try:
                r = await asyncio.wait_for(agent.run([text]), 120); o = r.output
                rows.append(dict(dish=key, text=text, valid=o.valid_meal, protein_g=o.protein_g, fat_g=o.fat_g, carbs_g=o.carbs_g,
                                 insights=[dict(type=i.type.value, body=i.body) for i in o.meal_insights]))
                print(key, "ok", attempt, flush=True); break
            except Exception as e:
                print("ERR", key, attempt, type(e).__name__, str(e)[:70].replace("\n", " "), flush=True); await asyncio.sleep(4 * attempt)
        json.dump(dict(model=config.GOOGLE_MODEL_NAME, rows=rows), open(out, "w"), ensure_ascii=False, indent=1)
asyncio.run(main(sys.argv[1]))
