"""
Prompt optimization utilities to reduce token usage and improve efficiency.

This module provides functions to:
- Optimize prompts by removing redundancy
- Compress prompts while maintaining meaning
- Extract key information from long texts
- Create concise agent instructions
"""

import re
from typing import Dict, Any, List, Optional


class PromptOptimizer:
    """Optimizes prompts to reduce token usage while maintaining quality."""
    
    def __init__(self):
        """Initialize the prompt optimizer."""
        self.common_phrases = {
            'please': '',
            'kindly': '',
            'i would like to': '',
            'i need to': '',
            'i want to': '',
            'as you can see': '',
            'it is important to note that': '',
            'it should be noted that': '',
            'in order to': 'to',
            'in the event that': 'if',
            'due to the fact that': 'because',
            'for the purpose of': 'for',
            'with regard to': 'about',
            'in relation to': 'about',
            'at this point in time': 'now',
            'in the near future': 'soon',
        }
    
    def optimize_prompt(self, prompt: str, max_length: Optional[int] = None) -> str:
        """
        Optimize a prompt by removing redundancy and compressing text.
        
        Args:
            prompt: The original prompt text
            max_length: Optional maximum length to compress to
            
        Returns:
            Optimized prompt
        """
        # Remove extra whitespace
        prompt = re.sub(r'\s+', ' ', prompt)
        prompt = prompt.strip()
        
        # Remove common redundant phrases
        for phrase, replacement in self.common_phrases.items():
            pattern = re.compile(re.escape(phrase), re.IGNORECASE)
            prompt = pattern.sub(replacement, prompt)
        
        # Remove redundant punctuation
        prompt = re.sub(r'\.{2,}', '.', prompt)
        prompt = re.sub(r'\s+([,.!?;:])', r'\1', prompt)
        
        # Remove empty parentheses and brackets
        prompt = re.sub(r'\(\s*\)', '', prompt)
        prompt = re.sub(r'\[\s*\]', '', prompt)
        
        # Compress if max_length specified
        if max_length and len(prompt) > max_length:
            prompt = self._compress_text(prompt, max_length)
        
        return prompt.strip()
    
    def _compress_text(self, text: str, max_length: int) -> str:
        """Compress text to fit within max_length while preserving key information."""
        if len(text) <= max_length:
            return text
        
        # Try to compress by removing less important parts
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Keep important sentences (those with keywords)
        important_keywords = ['must', 'required', 'important', 'critical', 'essential', 'key']
        important_sentences = []
        other_sentences = []
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in important_keywords):
                important_sentences.append(sentence)
            else:
                other_sentences.append(sentence)
        
        # Build compressed text
        compressed = ' '.join(important_sentences)
        
        # Add other sentences if space allows
        for sentence in other_sentences:
            if len(compressed + ' ' + sentence) <= max_length:
                compressed += ' ' + sentence
            else:
                break
        
        # If still too long, truncate intelligently
        if len(compressed) > max_length:
            # Try to cut at sentence boundary
            words = compressed.split()
            result = []
            for word in words:
                if len(' '.join(result + [word])) <= max_length - 3:
                    result.append(word)
                else:
                    break
            compressed = ' '.join(result) + '...'
        
        return compressed
    
    def extract_key_info(self, text: str, max_sentences: int = 3) -> str:
        """
        Extract key information from long text.
        
        Args:
            text: The text to extract from
            max_sentences: Maximum number of sentences to extract
            
        Returns:
            Extracted key information
        """
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Score sentences by importance (keyword density, length, position)
        scored_sentences = []
        for i, sentence in enumerate(sentences):
            score = 0
            
            # Position weight (first and last sentences are more important)
            if i == 0 or i == len(sentences) - 1:
                score += 2
            
            # Keyword weight
            important_keywords = ['must', 'required', 'important', 'critical', 'essential', 
                                 'key', 'main', 'primary', 'significant']
            keyword_count = sum(1 for kw in important_keywords if kw in sentence.lower())
            score += keyword_count
            
            # Length weight (medium length sentences are often more informative)
            length = len(sentence.split())
            if 10 <= length <= 30:
                score += 1
            
            scored_sentences.append((score, sentence))
        
        # Sort by score and take top sentences
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        selected = [s[1] for s in scored_sentences[:max_sentences]]
        
        return '. '.join(selected) + '.' if selected else text[:200]
    
    def create_concise_instruction(self, task: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Create a concise instruction for an agent.
        
        Args:
            task: The task description
            context: Optional context information
            
        Returns:
            Concise instruction
        """
        instruction = f"Task: {task}"
        
        if context:
            # Add only essential context
            if 'format' in context:
                instruction += f"\nFormat: {context['format']}"
            if 'constraints' in context:
                constraints = context['constraints']
                if isinstance(constraints, list):
                    constraints = ', '.join(constraints[:3])  # Limit to 3 constraints
                instruction += f"\nConstraints: {constraints}"
        
        return self.optimize_prompt(instruction)
    
    def optimize_job_description(self, job_description: str, max_length: int = 2000) -> str:
        """
        Optimize job description for agent processing.
        
        Args:
            job_description: The full job description
            max_length: Maximum length to compress to
            
        Returns:
            Optimized job description
        """
        # Remove HTML tags if present
        job_description = re.sub(r'<[^>]+>', '', job_description)
        
        # Remove extra whitespace
        job_description = re.sub(r'\s+', ' ', job_description)
        
        # Extract key sections
        sections = {
            'requirements': self._extract_section(job_description, ['requirements', 'qualifications', 'must have']),
            'responsibilities': self._extract_section(job_description, ['responsibilities', 'duties', 'role']),
            'skills': self._extract_section(job_description, ['skills', 'technologies', 'tools']),
        }
        
        # Rebuild with key sections
        optimized = []
        for section_name, section_content in sections.items():
            if section_content:
                optimized.append(f"{section_name.title()}: {section_content[:500]}")
        
        result = ' '.join(optimized)
        
        # If still too long, compress
        if len(result) > max_length:
            result = self._compress_text(result, max_length)
        
        return result if result else job_description[:max_length]
    
    def _extract_section(self, text: str, keywords: List[str]) -> Optional[str]:
        """Extract a section from text based on keywords."""
        text_lower = text.lower()
        for keyword in keywords:
            pattern = rf'{keyword}[:\s]+([^.!?]+(?:[.!?][^.!?]+)*)'
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None


# Global instance
prompt_optimizer = PromptOptimizer()

