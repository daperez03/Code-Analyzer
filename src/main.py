import asyncio
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from domain.constants import EVALUATOR_USER_PROMPT, EVALUATOR_SYSTEM_PROMPT, EVALUATOR_JSON_SCHEMA
from dependencies import benchmark_use_case

async def main(
    runs: int | range,
    model: str,
    model_id: str,
    dataset: str,
    dataset_id: str,
    parameters: dict,
    parameters_id: str,
    save_path: str):
    await benchmark_use_case.execute(
        id_prefix=f"{dataset_id}_{model_id}_{parameters_id}",
        runs=runs,
        dataset=dataset,
        model=model,
        user_prompt=EVALUATOR_USER_PROMPT,
        system_prompt=EVALUATOR_SYSTEM_PROMPT,
        json_schema=EVALUATOR_JSON_SCHEMA,
        parameters=parameters,
        save_path=save_path
    )

if __name__ == "__main__":
    runs = 1
    model = "deepseek-ai/DeepSeek-V4.1-Flash-1017:deepinfra"
    model_id = "M1"
    parameters = {
        "temperature": 1.0,
        "top_p": 1.0,
        "extra_body": {
            "chat_template_kwargs": {
                "enable_thinking": True,
                "preserve_thinking": False
            }
        }
    }
    parameters_id = "P3"
    save_path = "resources/results"

    # dataset = "2014-07-31-chrome-v5-0-375-54"
    # dataset_id = "D4"
    # asyncio.run(main(
    #     runs=runs,
    #     model=model,
    #     model_id=model_id,
    #     dataset=dataset,
    #     dataset_id=dataset_id,
    #     parameters=parameters,
    #     parameters_id=parameters_id,
    #     save_path=save_path
    # ))

    dataset = "2015-03-31-wordpress-v2-0"
    dataset_id = "D3"
    asyncio.run(main(
        runs=runs,
        model=model,
        model_id=model_id,
        dataset=dataset,
        dataset_id=dataset_id,
        parameters=parameters,
        parameters_id=parameters_id,
        save_path=save_path
    ))

    # dataset = "2017-09-18-klocwork-test-suite"
    # dataset_id = "D2"
    # asyncio.run(main(
    #     runs=runs,
    #     model=model,
    #     model_id=model_id,
    #     dataset=dataset,
    #     dataset_id=dataset_id,
    #     parameters=parameters,
    #     parameters_id=parameters_id,
    #     save_path=save_path
    # ))

    # dataset = "2022-08-02-php-test-suite-xss-v1-0-0"
    # dataset_id = "D1"
    # asyncio.run(main(
    #     runs=runs,
    #     model=model,
    #     model_id=model_id,
    #     dataset=dataset,
    #     dataset_id=dataset_id,
    #     parameters=parameters,
    #     parameters_id=parameters_id,
    #     save_path=save_path
    # ))