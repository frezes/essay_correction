"""
LLM Essay Correction Module
Handles essay correction using OpenAI-compatible API
"""

from typing import Dict, Optional
import os


class EssayCorrector:
    """Handles essay correction using LLM"""

    def __init__(self, api_key: str, api_base: str = "https://api.openai.com/v1", model: str = "gpt-4"):
        """
        Initialize essay corrector

        Args:
            api_key: API key for authentication
            api_base: Base URL for API (default: OpenAI)
            model: Model name to use for correction
        """
        self.api_key = api_key
        self.api_base = api_base.rstrip("/")
        self.model = model
        self.client = None

    def _get_client(self):
        """Lazy initialization of OpenAI client"""
        if self.client is None:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key, base_url=self.api_base)
            except ImportError:
                raise ImportError(
                    "OpenAI library not installed. Please run: pip install openai"
                )
        return self.client

    def correct_essay(self, essay_text: str, custom_prompt_path: Optional[str] = None) -> Dict:
        """
        Correct and grade an essay

        Args:
            essay_text: Raw essay text to correct
            custom_prompt_path: Optional path to custom prompt template file

        Returns:
            Dictionary containing corrected essay, feedback, and suggestions
        """
        client = self._get_client()
        prompt = self._build_prompt(essay_text, custom_prompt_path)

        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert essay grader and writing tutor."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )

        return self._parse_response(response.choices[0].message.content)

    def _build_prompt(self, essay_text: str, custom_prompt_path: Optional[str] = None) -> str:
        """
        Build the prompt for essay correction from local file

        Args:
            essay_text: Essay text to correct
            custom_prompt_path: Optional path to custom prompt template file

        Returns:
            Formatted prompt string

        Raises:
            FileNotFoundError: If prompt template file doesn't exist
        """
        # Determine which prompt template to use
        if custom_prompt_path:
            if not os.path.exists(custom_prompt_path):
                raise FileNotFoundError(f"Custom prompt file not found: {custom_prompt_path}")
            prompt_file = custom_prompt_path
        else:
            # Use default prompt template in the same directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            prompt_file = os.path.join(current_dir, "prompt_template.txt")

        # Read the prompt template
        with open(prompt_file, "r", encoding="utf-8") as f:
            prompt_template = f.read()

        # Replace the essay text placeholder
        return prompt_template.format(essay_text=essay_text)

    def _parse_response(self, response: str) -> Dict:
        """
        Parse the LLM response

        Args:
            response: Raw response from LLM

        Returns:
            Parsed response dictionary
        """
        import json
        import re

        # Try to extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # Fallback: return raw response with basic structure
        return {
            "original_text": "",
            "corrected_text": response,
            "grammar_corrections": [],
            "feedback": response,
            "suggestions": [],
            "score": None,
            "score_breakdown": {}
        }
