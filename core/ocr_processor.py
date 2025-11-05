"""
OCR Processor Module
Handles document layout parsing using PaddleOCR-VL API
"""

import base64
import os
from typing import Dict, List, Tuple, Optional
import requests


class OCRProcessor:
    """Handles OCR processing using PaddleOCR-VL API"""

    def __init__(self, api_url: str, api_token: str):
        """
        Initialize OCR processor with API credentials

        Args:
            api_url: PaddleOCR-VL API endpoint
            api_token: API authentication token
        """
        self.api_url = api_url
        self.api_token = api_token
        self.headers = {
            "Authorization": f"token {api_token}",
            "Content-Type": "application/json"
        }

    def process_image(self, image_path: str) -> Dict:
        """
        Process an image and extract text using PaddleOCR-VL

        Args:
            image_path: Path to the image file

        Returns:
            Dictionary containing parsed text and metadata

        Raises:
            FileNotFoundError: If image file doesn't exist
            requests.RequestException: If API call fails
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")

        with open(image_path, "rb") as file:
            file_bytes = file.read()
            file_data = base64.b64encode(file_bytes).decode("ascii")

        # For PDF documents, set `fileType` to 0; for images, set `fileType` to 1
        payload = {"file": file_data, "fileType": 1}

        response = requests.post(self.api_url, json=payload, headers=self.headers)

        if response.status_code != 200:
            raise requests.RequestException(
                f"API request failed with status code {response.status_code}: {response.text}"
            )

        result = response.json()["result"]
        return self._extract_text_from_result(result)

    def _extract_text_from_result(self, result: Dict) -> Dict:
        """
        Extract text and images from API result

        Args:
            result: Raw API response result

        Returns:
            Processed result with text and images
        """
        extracted_text = []
        extracted_images = {}

        for i, res in enumerate(result["layoutParsingResults"]):
            # Extract markdown text
            if "markdown" in res and "text" in res["markdown"]:
                extracted_text.append(res["markdown"]["text"])

            # Extract images from markdown
            if "markdown" in res and "images" in res["markdown"]:
                for img_path, img_url in res["markdown"]["images"].items():
                    extracted_images[img_path] = img_url

        return {
            "text": "\n".join(extracted_text),
            "images": extracted_images,
            "raw_result": result
        }
