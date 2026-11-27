"""Measure latency (K2), token usage (K7) and model macros (for K1) with the app's own prompt and model."""
import asyncio, json, sys, time
from pydantic_ai import Agent
from app.agent import _build_gemini_model
from app.model_output import ModelAnswer
from app.prompt import build_system_prompt
from app.settings import config

DISHES = [
 ("rice", "200 g of cooked white rice"), ("chicken", "150 g of roasted chicken breast without skin"),
 ("banana", "120 g banana"), ("apple", "180 g apple with skin"), ("egg", "2 hard-boiled eggs, 100 g"),
 ("oatmeal", "250 g of oatmeal porridge cooked with water"), ("milk", "250 g of whole milk"),
 ("salmon", "150 g of baked Atlantic salmon"), ("broccoli", "150 g of boiled broccoli"),
 ("bread", "60 g of white bread"), ("potato", "200 g of baked potato with skin"), ("pasta", "200 g of cooked pasta"),
 ("cheddar", "40 g of cheddar cheese"), ("almonds", "30 g of almonds"), ("avocado", "150 g of raw avocado"),
 ("beef", "150 g of pan-broiled ground beef patty, 85% lean"), ("yogurt", "170 g of plain nonfat Greek yogurt"),
 ("olive_oil", "14 g of olive oil"), ("pizza", "1 slice of cheese pizza, 107 g"), ("fries", "117 g of french fries"),
]
REPS = 3
async def main(out):
    model = _build_gemini_model(config.GOOGLE_API_KEY, config.GOOGLE_MODEL_NAME)
    agent = Agent(model, system_prompt=build_system_prompt("English"), output_type=ModelAnswer)
    rows = []
    for key, text in DISHES:
        for rep in range(REPS):
            for attempt in range(1, 6):
                t0 = time.perf_counter()
                try:
                    r = await agent.run([text]); dt = time.perf_counter() - t0
                    u = r.usage(); o = r.output
                    rows.append(dict(dish=key, text=text, rep=rep, attempt=attempt, secs=round(dt, 3),
                        input_tokens=u.input_tokens, output_tokens=u.output_tokens, requests=u.requests,
                        valid=o.valid_meal, protein_g=o.protein_g, fat_g=o.fat_g, carbs_g=o.carbs_g, grams=o.estimated_grams))
                    print(key, rep, attempt, round(dt, 2), u.input_tokens, u.output_tokens, flush=True); break
                except Exception as e:
                    print("ERR", key, rep, attempt, type(e).__name__, str(e)[:90].replace("\n", " "), flush=True)
                    await asyncio.sleep(4 * attempt)
            json.dump(dict(model=config.GOOGLE_MODEL_NAME, rows=rows), open(out, "w"), ensure_ascii=False, indent=1)
asyncio.run(main(sys.argv[1]))
