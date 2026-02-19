import os
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
from langsmith import traceable

# Load variables from .env
load_dotenv()

# Initialize the client as you specified
client = InferenceClient(
    provider="nscale",
    api_key=os.environ.get("HF_TOKEN"),
)

@traceable(run_type="llm", name="HuggingFace_SDXL_Image_Gen")
def generate_ad_image(prompt: str):
    """
    Sends a text prompt to HuggingFace using the InferenceClient.
    Returns a PIL.Image object.
    """
    
    marketing_prompt = f"""You are an elite AI Creative Director + Performance Marketer.Generate HIGH-CONVERTING ad creatives for {prompt}
        Rules:
        - Be bold, modern, emotionally strong.
        - Avoid generic marketing language.
        - Focus on conversion + scroll-stopping impact.
        - Stay 100% consistent with brand tone and audience.

        Output format:

        1. Core Ad Angle (1 line)
        2. Emotional Trigger used
        3. Primary Ad Copy (short + high impact)
        4. 5 Headlines (attention-grabbing)
        5. 3 CTA variations
        6. Visual Creative Brief (for image model):
        - Scene
        - Subject
        - Style
        - Lighting
        - Mood
        - Color tone
        - Composition
        7. 3 Hook variations for A/B testing

        Think like a top global ad agency creating viral performance ads."""
    
    
    image = client.text_to_image(
        marketing_prompt,
        model="stabilityai/stable-diffusion-xl-base-1.0",
    )
    
    return image