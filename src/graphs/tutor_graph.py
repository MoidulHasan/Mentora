"""
LangGraph workflow for managing tutoring conversation flow
"""
from typing import TypedDict, Literal, Optional
from langgraph.graph import StateGraph, END
from src.chains.tutor_chains import tutor_chains
from src.models.database import MessageType


class TutorState(TypedDict):
    """State for the tutoring conversation workflow"""
    session_id: str
    student_id: str
    topic: str
    difficulty_level: str
    previous_topics: list

    # Current conversation state
    current_explanation: Optional[str]
    current_question: Optional[str]
    student_response: Optional[str]

    # Evaluation results
    comprehension_score: float
    needs_clarification: bool
    feedback: str

    # Response to send back
    tutor_message: str
    message_type: str

    # Flow control
    next_action: str


class TutorWorkflow:
    """LangGraph workflow for tutoring sessions"""

    def __init__(self):
        """Initialize the tutoring workflow graph"""
        self.graph = self._build_graph()

    async def provide_explanation(self, state: TutorState) -> TutorState:
        """Node: Provide explanation of the topic"""
        explanation = await tutor_chains.generate_explanation(
            topic=state["topic"],
            difficulty_level=state["difficulty_level"],
            previous_topics=state.get("previous_topics", []),
            student_context=""
        )

        state["current_explanation"] = explanation
        state["tutor_message"] = explanation
        state["message_type"] = MessageType.TUTOR_EXPLANATION.value
        state["next_action"] = "ask_question"

        return state

    async def ask_follow_up_question(self, state: TutorState) -> TutorState:
        """Node: Generate and ask a follow-up question"""
        question = await tutor_chains.generate_follow_up_question(
            topic=state["topic"],
            difficulty_level=state["difficulty_level"],
            explanation=state["current_explanation"]
        )

        state["current_question"] = question
        state["tutor_message"] = question
        state["message_type"] = MessageType.TUTOR_QUESTION.value
        state["next_action"] = "wait_for_response"

        return state

    async def evaluate_student_response(self, state: TutorState) -> TutorState:
        """Node: Evaluate the student's response"""
        evaluation = await tutor_chains.evaluate_response(
            topic=state["topic"],
            question=state["current_question"],
            student_response=state["student_response"]
        )

        state["comprehension_score"] = evaluation["score"]
        state["needs_clarification"] = evaluation["needs_clarification"]
        state["feedback"] = evaluation["feedback"]
        state["tutor_message"] = evaluation["feedback"]
        state["message_type"] = MessageType.TUTOR_FEEDBACK.value

        # Decide next action based on evaluation
        if state["needs_clarification"]:
            state["next_action"] = "provide_clarification"
        else:
            state["next_action"] = "complete"

        return state

    async def provide_clarification(self, state: TutorState) -> TutorState:
        """Node: Provide clarification if student is confused"""
        clarification = await tutor_chains.generate_clarification(
            topic=state["topic"],
            original_explanation=state["current_explanation"],
            question=state["current_question"],
            student_response=state["student_response"],
            feedback=state["feedback"]
        )

        state["tutor_message"] = clarification
        state["message_type"] = MessageType.CLARIFICATION.value
        state["next_action"] = "ask_question"  # Ask another question after clarification

        return state

    def route_after_evaluation(self, state: TutorState) -> Literal["clarify", "complete"]:
        """Conditional edge: Route based on evaluation result"""
        if state["needs_clarification"]:
            return "clarify"
        else:
            return "complete"

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(TutorState)

        # Add nodes
        workflow.add_node("explain", self.provide_explanation)
        workflow.add_node("question", self.ask_follow_up_question)
        workflow.add_node("evaluate", self.evaluate_student_response)
        workflow.add_node("clarify", self.provide_clarification)

        # Set entry point
        workflow.set_entry_point("explain")

        # Add edges
        workflow.add_edge("explain", "question")
        workflow.add_edge("question", END)  # Wait for student response
        workflow.add_edge("evaluate", END)  # Send feedback and wait
        workflow.add_edge("clarify", "question")  # After clarification, ask new question

        return workflow.compile()

    async def start_explanation(
        self,
        session_id: str,
        student_id: str,
        topic: str,
        difficulty_level: str,
        previous_topics: list = None
    ) -> dict:
        """Start a new explanation workflow"""
        initial_state = TutorState(
            session_id=session_id,
            student_id=student_id,
            topic=topic,
            difficulty_level=difficulty_level,
            previous_topics=previous_topics or [],
            current_explanation=None,
            current_question=None,
            student_response=None,
            comprehension_score=0.0,
            needs_clarification=False,
            feedback="",
            tutor_message="",
            message_type="",
            next_action="explain"
        )

        # Run through explain -> question
        result = await self.graph.ainvoke(initial_state)
        return result

    async def process_student_response(
        self,
        state: TutorState,
        student_response: str
    ) -> dict:
        """Process student's response and provide feedback"""
        state["student_response"] = student_response

        # Run evaluation
        result = await self.evaluate_student_response(state)

        # If needs clarification, provide it
        if result["needs_clarification"]:
            result = await self.provide_clarification(result)

        return result


# Global workflow instance
tutor_workflow = TutorWorkflow()
