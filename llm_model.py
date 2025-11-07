import os
from openai import OpenAI
from groq import Groq as GroqClient
import anthropic
from typing import Union

class LLMModel:
    def __init__(self, model_id: str, api_key: str):
        self.model_id = model_id
        self.api_key = api_key
        self.client = None
        self.provider = self._detect_provider()
        
    def _detect_provider(self):
        model_lower = self.model_id.lower()
        if 'gpt' in model_lower:
            return 'openai'
        elif 'claude' in model_lower:
            return 'anthropic'
        else:
            return 'groq'
    
    async def generate_response(self, messages: list, temperature: float = 0.7) -> str:
        try:
            if self.provider == 'openai':
                return await self._openai_chat(messages, temperature)
            elif self.provider == 'anthropic':
                return await self._anthropic_chat(messages, temperature)
            else:
                return await self._groq_chat(messages, temperature)
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    async def _openai_chat(self, messages: list, temperature: float) -> str:
        client = OpenAI(api_key=self.api_key)
        response = client.chat.completions.create(
            model=self.model_id,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    async def _groq_chat(self, messages: list, temperature: float) -> str:
        client = GroqClient(api_key=self.api_key)
        response = client.chat.completions.create(
            model=self.model_id,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    async def _anthropic_chat(self, messages: list, temperature: float) -> str:
        client = anthropic.AsyncAnthropic(api_key=self.api_key)
        
        # Convert to Anthropic format
        system_message = None
        conversation_messages = []
        
        for msg in messages:
            if msg['role'] == 'system':
                system_message = msg['content']
            else:
                conversation_messages.append(msg)
        
        response = await client.messages.create(
            model=self.model_id,
            system=system_message,
            messages=conversation_messages,
            temperature=temperature,
            max_tokens=4000
        )
        return response.content[0].text

def get_model(model_id: str, api_key: str) -> LLMModel:
    return LLMModel(model_id, api_key)