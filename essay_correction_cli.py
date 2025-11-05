#!/usr/bin/env python3
"""
Essay Correction CLI Tool
Command-line interface for essay recognition and correction
"""

import argparse
import sys
import json
from pathlib import Path
from typing import Optional

from core.ocr_processor import OCRProcessor
from core.llm_correction import EssayCorrector
from core.config import config


def correct_essay(image_path: str, custom_prompt: Optional[str] = None, output_file: Optional[str] = None) -> None:
    """
    Complete workflow: OCR + LLM correction

    Args:
        image_path: Path to the essay image
        custom_prompt: Optional path to custom prompt template file
        output_file: Optional file to save results
    """
    print("=" * 60)
    print("Essay Correction Tool")
    print("=" * 60)

    # Validate configuration
    is_valid, errors = config.validate()
    if not is_valid:
        print("\n❌ Configuration Error:")
        for error in errors:
            print(f"   - {error}")
        print("\nPlease set the required environment variables.")
        sys.exit(1)

    try:
        # Step 1: OCR Processing
        print("\n📸 Step 1: Processing image with OCR...")
        ocr_processor = OCRProcessor(
            api_url=config.ocr_config.api_url,
            api_token=config.ocr_config.api_token
        )

        ocr_result = ocr_processor.process_image(image_path)
        extracted_text = ocr_result["text"]

        if not extracted_text.strip():
            print("⚠️  Warning: No text extracted from image")
            extracted_text = "[No text detected]"

        print(f"✅ OCR Complete - Extracted {len(extracted_text)} characters")

        # Step 2: LLM Correction
        print("\n✏️  Step 2: Correcting essay with LLM...")
        corrector = EssayCorrector(
            api_key=config.llm_config.api_key,
            api_base=config.llm_config.api_base,
            model=config.llm_config.model
        )

        correction_result = corrector.correct_essay(extracted_text, custom_prompt)

        # Step 3: Display Results
        print("\n" + "=" * 60)
        print("CORRECTION RESULTS")
        print("=" * 60)

        if correction_result.get("score") is not None:
            print(f"\n📊 Overall Score: {correction_result['score']}/100")

            if correction_result.get("score_breakdown"):
                print("\n📈 Score Breakdown:")
                for category, score in correction_result["score_breakdown"].items():
                    print(f"   - {category.capitalize()}: {score}/100")

        if correction_result.get("feedback"):
            print("\n💬 Feedback:")
            print(correction_result["feedback"])

        if correction_result.get("corrected_text"):
            print("\n✍️  Corrected Text:")
            print("-" * 60)
            print(correction_result["corrected_text"])
            print("-" * 60)

        if correction_result.get("grammar_corrections"):
            print("\n🔧 Grammar Corrections:")
            for i, correction in enumerate(correction_result["grammar_corrections"], 1):
                print(f"\n   {i}. \"{correction['original']}\" → \"{correction['correction']}\"")
                if correction.get("explanation"):
                    print(f"      💡 {correction['explanation']}")

        if correction_result.get("suggestions"):
            print("\n💡 Suggestions:")
            for suggestion in correction_result["suggestions"]:
                print(f"   - {suggestion}")

        # Step 4: Save Results
        if output_file:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            with open(output_path, "w", encoding="utf-8") as f:
                json.dump({
                    "image_path": image_path,
                    "custom_prompt": custom_prompt,
                    "extracted_text": extracted_text,
                    "correction_result": correction_result
                }, f, indent=2, ensure_ascii=False)

            print(f"\n💾 Results saved to: {output_path}")

        print("\n" + "=" * 60)
        print("✅ Correction Complete!")
        print("=" * 60)

    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        if "--debug" in sys.argv or "-d" in sys.argv:
            traceback.print_exc()
        sys.exit(1)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Essay Recognition and Correction Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --image test/test.jpg
  %(prog)s --image essay.jpg --prompt custom_prompt.txt
  %(prog)s --image handwritten_essay.jpg --output results.json
  %(prog)s --image essay.png --prompt my_prompt.txt --output results/
        """
    )

    parser.add_argument(
        "--image",
        "-i",
        required=True,
        help="Path to the essay image file"
    )

    parser.add_argument(
        "--prompt",
        "-p",
        type=str,
        help="Path to custom prompt template file"
    )

    parser.add_argument(
        "--output",
        "-o",
        type=str,
        help="Output file to save results (JSON format)"
    )

    parser.add_argument(
        "--debug",
        "-d",
        action="store_true",
        help="Enable debug mode"
    )

    args = parser.parse_args()

    correct_essay(
        image_path=args.image,
        custom_prompt=args.prompt,
        output_file=args.output
    )


if __name__ == "__main__":
    main()
