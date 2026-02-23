from ragas import evaluate
from ragas.metrics import Faithfulness, AnswerRelevancy, ContextPrecision
from datasets import Dataset

class RAGEvaluator:

    @staticmethod
    def evaluate_sample(question, answer, contexts, ground_truth):

        dataset = Dataset.from_dict({
            "question": [question],
            "answer": [answer],
            "contexts": [contexts],
            "ground_truth": [ground_truth]
        })

        result = evaluate(
            dataset,
            metrics=[Faithfulness(), AnswerRelevancy(), ContextPrecision()]
        )

        return result