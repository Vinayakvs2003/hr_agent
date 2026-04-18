import json
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from db.base import AsyncSessionLocal
from agents.interview_agent import interview_agent
from agents.chatbot_agent import chatbot_agent

router = APIRouter(tags=["websockets"])

# In-memory session store for short-term memory
interview_sessions: dict[str, dict] = {}
chat_sessions: dict[str, list] = {}


@router.websocket("/ws/interview/{candidate_id}")
async def interview_websocket(websocket: WebSocket, candidate_id: str):
    """
    WebSocket for timed technical interview.
    Protocol:
      Client -> {"type": "start"}
      Server -> {"type": "question", "index": 0, "question": "...", "total": 5}
      Client -> {"type": "answer", "index": 0, "answer": "...", "time_taken": 25}
      Server -> {"type": "evaluated", "index": 0, "score": 8, "reasoning": "..."}
      ... repeat for all questions ...
      Server -> {"type": "complete", "total_score": 75.0}
    """
    await websocket.accept()

    async with AsyncSessionLocal() as db:
        try:
            # Generate questions (short-term session state)
            questions = await interview_agent.generate_questions(db, candidate_id)
            session = {
                "questions": questions,
                "qa_history": [],
                "current_index": 0,
            }
            interview_sessions[candidate_id] = session

            # Send first question
            await websocket.send_json({
                "type": "question",
                "index": 0,
                "question": questions[0],
                "total": len(questions),
            })

            while True:
                data = await websocket.receive_text()
                msg = json.loads(data)

                if msg["type"] == "answer":
                    idx = msg["index"]
                    answer = msg.get("answer", "")
                    time_taken = msg.get("time_taken", 30)

                    # Backend enforcement: time > 30s = no credit
                    if time_taken > 30:
                        answer = ""

                    # Evaluate answer using agent (carries qa_history as short-term memory)
                    result = await interview_agent.evaluate_answer(
                        db,
                        candidate_id,
                        session["questions"][idx],
                        answer,
                        time_taken,
                        idx,
                        session["qa_history"],
                    )

                    session["qa_history"].append(result)
                    session["current_index"] = idx + 1

                    await websocket.send_json({
                        "type": "evaluated",
                        "index": idx,
                        "score": result.get("score"),
                        "reasoning": result.get("reasoning"),
                    })

                    # Send next question or finalize
                    next_idx = idx + 1
                    if next_idx < len(questions):
                        await websocket.send_json({
                            "type": "question",
                            "index": next_idx,
                            "question": questions[next_idx],
                            "total": len(questions),
                        })
                    else:
                        total_score = await interview_agent.finalize(
                            db, candidate_id, session["qa_history"]
                        )
                        await websocket.send_json({
                            "type": "complete",
                            "total_score": total_score,
                        })
                        break

        except WebSocketDisconnect:
            pass
        except Exception as e:
            await websocket.send_json({"type": "error", "message": str(e)})
        finally:
            interview_sessions.pop(candidate_id, None)


@router.websocket("/ws/chat/{session_id}")
async def chat_websocket(websocket: WebSocket, session_id: str):
    """
    WebSocket for HR chatbot.
    Protocol:
      Client -> {"message": "How many candidates passed ATS?"}
      Server -> {"response": "...", "action": null}
    """
    await websocket.accept()

    if session_id not in chat_sessions:
        chat_sessions[session_id] = []  # short-term conversation memory

    async with AsyncSessionLocal() as db:
        try:
            while True:
                data = await websocket.receive_text()
                msg = json.loads(data)
                user_message = msg.get("message", "")

                if not user_message:
                    continue

                # Add to short-term memory
                chat_sessions[session_id].append({"role": "user", "content": user_message})

                result = await chatbot_agent.run(
                    db,
                    session_id,
                    user_message,
                    chat_sessions[session_id][:-1],  # history without current message
                )

                response_text = result["response"]
                chat_sessions[session_id].append({"role": "assistant", "content": response_text})

                await websocket.send_json({
                    "response": response_text,
                    "action": result.get("action"),
                })

        except WebSocketDisconnect:
            pass
        except Exception as e:
            await websocket.send_json({"response": f"Error: {str(e)}", "action": None})
