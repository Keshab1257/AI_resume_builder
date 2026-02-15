import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import services
from app.services.text_analyzer import analyze_text
from app.services.prompt_builder import build_objective_prompt
from app.services.llm_service import query_model
from app.services.ats_engine import optimize_output


def run_objective_pipeline():
    print("\n=== Resume Objective Enhancer Test ===\n")

    role = input("Enter target role (e.g., backend_developer): ").strip()
    experience_level = input("Enter experience level (fresher/experienced): ").strip()
    user_input = input("Enter raw objective text:\n").strip()

    if not user_input:
        print("Input cannot be empty.")
        sys.exit(1)

    print("\n--- Analyzing Text ---")
    analysis = analyze_text(user_input)
    print(f"Word Count: {analysis['word_count']}")
    print(f"Mode: {analysis['mode']}")

    print("\n--- Building Prompt ---")
    prompt = build_objective_prompt(
        role=role,
        experience_level=experience_level,
        cleaned_text=analysis["cleaned_text"],
        mode=analysis["mode"]
    )

    print("\n--- Sending to Model Ollama ---")
    try:
        raw_output = query_model(prompt)
    except Exception as e:
        print(f"Model error: {e}")
        sys.exit(1)

    print("\n--- Raw Model Output ---")
    print(raw_output)

    print("\n--- Applying ATS Optimization ---")
    final_output = optimize_output("objective", raw_output)

    print("\n=== Final Optimized Objective ===\n")
    print(final_output)
    print("\n==================================\n")


if __name__ == "__main__":
    run_objective_pipeline()