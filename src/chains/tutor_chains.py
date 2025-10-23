"""
LangChain chains for tutoring operations
"""
from langchain_openai import ChatOpenAI
from langchain.chains import LLMChain
from src.chains.prompts import (
    explanation_prompt,
    question_prompt,
    evaluation_prompt,
    clarification_prompt,
    topic_selection_prompt,
    summary_prompt
)
from src.core.config import settings


class TutorChains:
    """Collection of LangChain chains for tutoring operations"""

    def __init__(self):
        """Initialize LLM and chains"""
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=settings.TEMPERATURE,
            max_tokens=settings.MAX_TOKENS,
            openai_api_key=settings.OPENAI_API_KEY
        )

        # Initialize chains
        self.explanation_chain = LLMChain(
            llm=self.llm,
            prompt=explanation_prompt,
            verbose=settings.DEBUG_MODE
        )

        self.question_chain = LLMChain(
            llm=self.llm,
            prompt=question_prompt,
            verbose=settings.DEBUG_MODE
        )

        self.evaluation_chain = LLMChain(
            llm=self.llm,
            prompt=evaluation_prompt,
            verbose=settings.DEBUG_MODE
        )

        self.clarification_chain = LLMChain(
            llm=self.llm,
            prompt=clarification_prompt,
            verbose=settings.DEBUG_MODE
        )

        self.topic_selection_chain = LLMChain(
            llm=self.llm,
            prompt=topic_selection_prompt,
            verbose=settings.DEBUG_MODE
        )

        self.summary_chain = LLMChain(
            llm=self.llm,
            prompt=summary_prompt,
            verbose=settings.DEBUG_MODE
        )

    async def generate_explanation(
        self,
        topic: str,
        difficulty_level: str,
        previous_topics: list = None,
        student_context: str = ""
    ) -> str:
        """Generate an explanation for a given topic"""
        previous_topics_str = ", ".join(previous_topics) if previous_topics else "None"

        result = await self.explanation_chain.arun(
            topic=topic,
            difficulty_level=difficulty_level,
            previous_topics=previous_topics_str,
            student_context=student_context or "No additional context provided"
        )
        return result.strip()

    async def generate_follow_up_question(
        self,
        topic: str,
        difficulty_level: str,
        explanation: str
    ) -> str:
        """Generate a follow-up question based on the explanation"""
        result = await self.question_chain.arun(
            topic=topic,
            difficulty_level=difficulty_level,
            explanation=explanation
        )
        return result.strip()

    async def evaluate_response(
        self,
        topic: str,
        question: str,
        student_response: str
    ) -> dict:
        """Evaluate student's response and return score, feedback, and clarification need"""
        result = await self.evaluation_chain.arun(
            topic=topic,
            question=question,
            student_response=student_response
        )

        # Parse the evaluation result
        lines = result.strip().split('\n')
        evaluation = {
            "score": 0.5,
            "needs_clarification": True,
            "feedback": "Unable to evaluate response properly."
        }

        for line in lines:
            if line.startswith("SCORE:"):
                try:
                    evaluation["score"] = float(line.split("SCORE:")[1].strip())
                except:
                    pass
            elif line.startswith("NEEDS_CLARIFICATION:"):
                clarification_text = line.split("NEEDS_CLARIFICATION:")[1].strip().upper()
                evaluation["needs_clarification"] = clarification_text == "YES"
            elif line.startswith("FEEDBACK:"):
                evaluation["feedback"] = line.split("FEEDBACK:")[1].strip()

        return evaluation

    async def generate_clarification(
        self,
        topic: str,
        original_explanation: str,
        question: str,
        student_response: str,
        feedback: str
    ) -> str:
        """Generate clarification for confused students"""
        result = await self.clarification_chain.arun(
            topic=topic,
            original_explanation=original_explanation,
            question=question,
            student_response=student_response,
            feedback=feedback
        )
        return result.strip()

    async def suggest_topic(
        self,
        student_input: str,
        difficulty_level: str,
        previous_topics: list = None,
        available_topics: list = None,
        student_interests: str = ""
    ) -> dict:
        """Suggest an appropriate topic based on student input"""
        previous_topics_str = ", ".join(previous_topics) if previous_topics else "None"
        available_topics_str = "\n".join([f"- {topic}" for topic in available_topics]) if available_topics else "Any topic"

        result = await self.topic_selection_chain.arun(
            difficulty_level=difficulty_level,
            previous_topics=previous_topics_str,
            student_interests=student_interests,
            available_topics=available_topics_str,
            student_input=student_input
        )

        # Parse the result
        lines = result.strip().split('\n')
        suggestion = {
            "topic": student_input,
            "reasoning": "Default topic selected"
        }

        for line in lines:
            if line.startswith("SUGGESTED_TOPIC:"):
                suggestion["topic"] = line.split("SUGGESTED_TOPIC:")[1].strip()
            elif line.startswith("REASONING:"):
                suggestion["reasoning"] = line.split("REASONING:")[1].strip()

        return suggestion

    async def summarize_conversation(self, conversation_history: str) -> str:
        """Summarize a conversation"""
        result = await self.summary_chain.arun(
            conversation_history=conversation_history
        )
        return result.strip()


# Global instance
tutor_chains = TutorChains()
