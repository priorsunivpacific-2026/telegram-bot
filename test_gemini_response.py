#!/usr/bin/env python3
"""
Test Gemini API response structure
"""
import os
import asyncio
import google.generativeai as genai

# Configure API
os.environ['GEMINI_API_KEY'] = 'AIzaSyAVkKzumoJKwsxzcyj9jwjbgvfR9bmetBI'
genai.configure(api_key=os.environ['GEMINI_API_KEY'])

async def test_gemini():
    # Create model
    model = genai.GenerativeModel(model_name='gemini-pro-latest')

    # Generation config
    generation_config = {
        'temperature': 0.7,
        'top_p': 0.95,
        'top_k': 40,
        'max_output_tokens': 512,
    }

    # Safety settings
    safety_settings = [
        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    ]

    # Test prompt
    prompt = "Hola, eres un agente turístico de Cali. Responde brevemente: ¿Qué lugares turísticos hay en Cali?"

    print("Enviando prompt...")

    # Call synchronously in executor
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        lambda: model.generate_content(
            prompt,
            generation_config=generation_config,
            safety_settings=safety_settings
        )
    )

    print(f"\nResponse type: {type(response)}")
    print(f"Has 'text' attr: {hasattr(response, 'text')}")
    print(f"Has 'candidates' attr: {hasattr(response, 'candidates')}")

    if hasattr(response, 'candidates'):
        print(f"Number of candidates: {len(response.candidates)}")

        if len(response.candidates) > 0:
            candidate = response.candidates[0]
            print(f"\nCandidate type: {type(candidate)}")
            print(f"Candidate has 'content': {hasattr(candidate, 'content')}")

            if hasattr(candidate, 'content'):
                content = candidate.content
                print(f"Content type: {type(content)}")
                print(f"Content has 'parts': {hasattr(content, 'parts')}")

                if hasattr(content, 'parts'):
                    print(f"Number of parts: {len(content.parts)}")

                    for i, part in enumerate(content.parts):
                        print(f"\nPart {i}:")
                        print(f"  Type: {type(part)}")
                        print(f"  Has 'text': {hasattr(part, 'text')}")
                        if hasattr(part, 'text'):
                            print(f"  Text length: {len(part.text)}")
                            print(f"  Text preview: {part.text[:100]}...")

    # Try simple access
    print("\n" + "="*60)
    print("Trying response.text:")
    try:
        text = response.text
        print(f"SUCCESS: {text[:200]}...")
    except Exception as e:
        print(f"FAILED: {type(e).__name__}: {e}")

    # Try manual extraction
    print("\n" + "="*60)
    print("Trying manual extraction:")
    try:
        text_parts = []
        for part in response.candidates[0].content.parts:
            if hasattr(part, 'text'):
                text_parts.append(part.text)
        text = ''.join(text_parts)
        print(f"SUCCESS: {text[:200]}...")
    except Exception as e:
        print(f"FAILED: {type(e).__name__}: {e}")

if __name__ == '__main__':
    asyncio.run(test_gemini())
