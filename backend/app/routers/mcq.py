from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ValidationError
from typing import List, Dict, Optional
from ..core import ai, security

router = APIRouter()

class MCQInput(BaseModel):
    text: str
    level: str = 'basic'

class MCQA(BaseModel):
    q: str
    options: List[str]
    answer: int
    id: Optional[str] = None
    difficulty: Optional[str] = None
    metadata: Optional[Dict] = None

class EvaluationInput(BaseModel):
    mcqs: List[MCQA]
    answers: Dict[str, int]

@router.post('/generate')
async def generate_mcq(req: MCQInput, user=Depends(security.get_current_user)):
    raw_mcqs = ai.generate_mcq(req.text, req.level)
    # print(f"Raw AI response: {raw_mcqs}")
    
    processed_mcqs = []
    
    for mcq in raw_mcqs:
        try:
            # Convert answer text to answer index
            if isinstance(mcq.get('answer'), str):
                answer_text = mcq['answer']
                options = mcq.get('options', [])
                
                # Find the index of the answer in the options
                try:
                    answer_index = options.index(answer_text)
                    mcq['answer'] = answer_index
                    print(f"Converted answer '{answer_text}' to index {answer_index}")
                except ValueError:
                    print(f"Warning: Answer '{answer_text}' not found in options {options}")
                    # Default to first option if answer not found
                    mcq['answer'] = 0
            
            # Remove explanation field as it's not in our model
            if 'explanation' in mcq:
                del mcq['explanation']
            
            # Validate the MCQ structure
            validated_mcq = MCQA(**mcq)
            processed_mcqs.append(validated_mcq.dict())
            
        except (ValueError, ValidationError) as e:
            print(f"Error processing MCQ {mcq}: {e}")
            continue
    
    print(f"Processed MCQs: {processed_mcqs}")
    return {'mcqs': processed_mcqs}

@router.post('/evaluate')
async def evaluate_mcq(req: EvaluationInput, user=Depends(security.get_current_user)):
    try:
        print(f"Raw request received")
        print(f"Request type: {type(req)}")
        print(f"MCQs count: {len(req.mcqs) if hasattr(req, 'mcqs') else 'No mcqs attr'}")
        print(f"Answers: {req.answers if hasattr(req, 'answers') else 'No answers attr'}")
        
        # Debug each MCQ
        for i, mcq in enumerate(req.mcqs):
            print(f"MCQ {i}: q={mcq.q[:50]}..., options_count={len(mcq.options)}, answer={mcq.answer} (type: {type(mcq.answer)})")
        
        score = 0
        total = len(req.mcqs)
        
        for i, mcq in enumerate(req.mcqs):
            user_answer = req.answers.get(str(i))
            correct_answer = mcq.answer
            print(f"Question {i}: User={user_answer}, Correct={correct_answer}")
            
            if str(i) in req.answers and req.answers[str(i)] == mcq.answer:
                score += 1
                print(f"Question {i}: CORRECT")
            else:
                print(f"Question {i}: INCORRECT")
        
        result = {
            'evaluation': {
                'score': score,
                'total': total
            }
        }
        print(f"Final evaluation result: {result}")
        return result
        
    except Exception as e:
        print(f"Error in evaluate_mcq: {str(e)}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")