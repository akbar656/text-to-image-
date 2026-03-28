import time
import requests
from PIL import Image, ImageEnhance, ImageFilter
from io import BytesIO
from config import HF_API_KEY

MODELS = [

"ByteDance/SDXL-Lightning",

"black-forest-labs/FLUX.1-dev",

"stabilityai/stable-diffusion-xl-base-1.0",

]

HEADERS = {"Authorization": f"Bearer {HF_API_KEY}", "Accept": "image/png"}

def generate_image_from_text(Prompt):
    """prompt -> PIL.Image (or raises Exception)."""
    payload, last_err = {"inputs":Prompt},None
    for model in MODELS:
        url= f"https://router.huggingface.co/hf-inference/models/{model}"

        for _ in range(3):
            r = requests.post(url, headers=HEADERS, json=payload, timeout=130)
            ct = (r.headers.get("content.type")or"").lower()

            if r.status_code == 503 and "application/json" in ct:
                try:
                    wait_s = int(r.json().get("estimated_time",5))
                except Exception:
                    wait_s = 5
                time.sleep(wait_s + 1)
                continue
            if r.status_code == 200 and "application/json" not in ct:
                try:
                    return Image.open(BytesIO(r.content)).convert("RGB")
                except Exception as e:
                    last_err = f"Request failed with status code 200: could not decode image bytes: {e}"
                    break
                
                try:
                    body = r.json() if "application/json" in ct else r.text
                except Exception:
                    last_err = f"Reguest failed with status code 500: Unknown error"
                raise Exception(last_err or "Request failed with status code 500: unknown error")
            
def post_process_image():
    """Returns the processed PIL.Image (same I/O as your code)"""
    image = ImageEnhance.Brightness(image).enhance(1.2)
    image= ImageEnhance.Contrast(Image).enhance(1.3)
    return image.filter(ImageFilter.GaussianBlur(radius=2))

def main():
    print("Welcome to the post-processing magic workshop")
    print("This program generates an image from text and applies post-processing effects")

    while True:
        user_input = input("Enter a description for the image (or 'exit' to quit):\n")
        if user_input.lower()=='exit':
            print("Goodbye!")
            break
        try:
            print("\Generating image..")
            image = generate_image_from_text(user_input)
            print("Applying post-processing effects...\n")
            processed_Image.show()
            
            save_option = input("Do you want to save the processed image? (yes/no):".strip().lower)
            if save_option == "yes":
                file_name = input("Enter a name for the image file(without extension): ").strip()
                processed_Image.save(f"{file_name}.png")
                print(f"Image saved us {file_name}.png/n")
            
            print("-" + 80 + "\n")
        except Exception as e:
            print(f"An error occurred: {e}\n")

if __name__ == "__main__":
    main()

            
                