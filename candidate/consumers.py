import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .llm_integration import InterviewManager

manager = InterviewManager()

class InterviewConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.interview_id = self.scope['url_route']['kwargs']['interview_id']
        await self.accept()
        
    async def receive(self, text_data):
        data = json.loads(text_data)
        
        if data['type'] == 'start_interview':
            await self.send(text_data=json.dumps({
                'type': 'question',
                'question': self.get_current_question()
            }))
        
        elif data['type'] == 'answer':
            evaluation = manager.evaluate_response(
                question=self.get_current_question(),
                answer=data['answer'],
                resume_analysis=self.interview.resume.analysis
            )
            
            await self.send(text_data=json.dumps({
                'type': 'evaluation',
                'evaluation': evaluation
            }))
            
            # Send next question or end interview
            if self.has_more_questions():
                await self.send(text_data=json.dumps({
                    'type': 'question',
                    'question': self.get_next_question()
                }))
            else:
                await self.send(text_data=json.dumps({
                    'type': 'interview_complete'
                }))
    
    def get_current_question(self):
        # Implement question tracking logic
        pass
    
    def get_next_question(self):
        # Implement question advancement logic
        pass
    
    def has_more_questions(self):
        # Implement question remaining check
        pass