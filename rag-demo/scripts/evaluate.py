from app.models import EvaluationItem
from app.service import evaluate, run_ingestion


def main() -> None:
    run_ingestion()
    items = [
        EvaluationItem(
            question="防汛期间发现管涌后多久内上报？",
            expected_keywords=["30 分钟", "现场记录"],
        ),
        EvaluationItem(
            question="水利工程验收资料通常包括哪些内容？",
            expected_keywords=["设计文件", "质量检测报告"],
        ),
        EvaluationItem(
            question="水利监测周报需要包含哪些结构？",
            expected_keywords=["周报", "风险研判"],
        ),
    ]
    results = evaluate(items)
    for result in results:
        print("=" * 80)
        print(f"Question: {result.question}")
        print(f"Passed: {result.passed}")
        print(f"Matched keywords: {', '.join(result.matched_keywords)}")
        print(result.answer)


if __name__ == "__main__":
    main()
