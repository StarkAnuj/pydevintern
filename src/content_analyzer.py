"""
Content Analysis Module

Handles text analysis, topic segmentation, and chapter metadata generation.
Uses NLP techniques to identify topic boundaries and generate meaningful chapter titles.
"""

import logging
from typing import Dict, List, Any, Tuple, Optional
import re
from pathlib import Path
import json

logger = logging.getLogger(__name__)

class ContentAnalyzer:
    """Analyzes transcript content for chapter segmentation"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize content analyzer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.similarity_threshold = config.get('similarity_threshold', 0.65)
        self.sentence_window = config.get('sentence_window', 3)
        self.keyword_count = config.get('keyword_extraction_count', 5)
        
        # Initialize NLP models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize NLP models for analysis"""
        try:
            # Initialize sentence transformer for semantic similarity
            from sentence_transformers import SentenceTransformer
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Initialize NLTK components
            import nltk
            try:
                nltk.data.find('tokenizers/punkt')
                nltk.data.find('corpora/stopwords')
                nltk.data.find('taggers/averaged_perceptron_tagger')
            except LookupError:
                logger.info("Downloading NLTK data...")
                nltk.download('punkt', quiet=True)
                nltk.download('stopwords', quiet=True)
                nltk.download('averaged_perceptron_tagger', quiet=True)
            
            logger.info("NLP models initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing NLP models: {e}")
            raise
    
    def find_chapter_boundaries(self, transcript: List[Dict[str, Any]]) -> List[float]:
        """
        Find chapter boundaries based on content analysis
        
        Args:
            transcript: List of transcript segments
            
        Returns:
            List of timestamp boundaries for chapters
        """
        try:
            logger.info("Analyzing content for chapter boundaries")
            
            if not transcript:
                return []
            
            # Combine transcript segments into sentences
            sentences = self._extract_sentences(transcript)
            
            if len(sentences) < 2:
                return [0.0]  # Single chapter
            
            # Calculate semantic similarities between sentence windows
            similarities = self._calculate_semantic_similarities(sentences)
            
            # Find topic boundaries based on similarity drops
            boundaries = self._identify_topic_boundaries(similarities, sentences)
            
            # Add start and end boundaries
            if boundaries[0] != 0.0:
                boundaries.insert(0, 0.0)
            
            video_end = transcript[-1]['end'] if transcript else 0.0
            if boundaries[-1] != video_end:
                boundaries.append(video_end)
            
            # Optimize boundaries based on duration constraints
            boundaries = self._optimize_boundaries(boundaries)
            
            logger.info(f"Found {len(boundaries)-1} chapter boundaries")
            return boundaries
            
        except Exception as e:
            logger.error(f"Error finding chapter boundaries: {e}")
            # Return simple time-based boundaries as fallback
            return self._fallback_boundaries(transcript)
    
    def generate_chapter_metadata(self, boundaries: List[float], 
                                transcript: List[Dict[str, Any]]) -> List['Chapter']:
        """
        Generate chapter titles and descriptions
        
        Args:
            boundaries: List of chapter boundary timestamps
            transcript: Original transcript segments
            
        Returns:
            List of Chapter objects with metadata
        """
        try:
            # Import Chapter class
            from .chapter_generator import Chapter
            
            logger.info("Generating chapter metadata")
            
            chapters = []
            
            for i in range(len(boundaries) - 1):
                start_time = boundaries[i]
                end_time = boundaries[i + 1]
                
                # Extract content for this chapter
                chapter_content = self._extract_chapter_content(
                    transcript, start_time, end_time
                )
                
                # Generate title
                title = self._generate_chapter_title(chapter_content, i + 1)
                
                # Generate description
                description = self._generate_chapter_description(chapter_content)
                
                # Extract keywords
                keywords = self._extract_keywords(chapter_content)
                
                # Calculate confidence score
                confidence = self._calculate_confidence(chapter_content, title)
                
                chapter = Chapter(
                    id=i + 1,
                    title=title,
                    start_time=start_time,
                    end_time=end_time,
                    description=description,
                    keywords=keywords,
                    confidence=confidence
                )
                
                chapters.append(chapter)
            
            logger.info(f"Generated metadata for {len(chapters)} chapters")
            return chapters
            
        except Exception as e:
            logger.error(f"Error generating chapter metadata: {e}")
            raise
    
    def _extract_sentences(self, transcript: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract and segment sentences from transcript
        
        Args:
            transcript: List of transcript segments
            
        Returns:
            List of sentence dictionaries with timestamps
        """
        try:
            import nltk
            
            sentences = []
            
            for segment in transcript:
                text = segment['text']
                start_time = segment['start']
                end_time = segment['end']
                segment_duration = end_time - start_time
                
                # Split into sentences
                sentence_list = nltk.sent_tokenize(text)
                
                if not sentence_list:
                    continue
                
                # Estimate timing for each sentence
                sentence_duration = segment_duration / len(sentence_list)
                
                for j, sentence in enumerate(sentence_list):
                    sentence_start = start_time + (j * sentence_duration)
                    sentence_end = start_time + ((j + 1) * sentence_duration)
                    
                    sentences.append({
                        'text': sentence.strip(),
                        'start': sentence_start,
                        'end': sentence_end,
                        'confidence': segment.get('confidence', 0.0)
                    })
            
            return sentences
            
        except Exception as e:
            logger.error(f"Error extracting sentences: {e}")
            return []
    
    def _calculate_semantic_similarities(self, sentences: List[Dict[str, Any]]) -> List[float]:
        """
        Calculate semantic similarities between sentence windows
        
        Args:
            sentences: List of sentence dictionaries
            
        Returns:
            List of similarity scores
        """
        try:
            from sklearn.metrics.pairwise import cosine_similarity
            import numpy as np
            
            if len(sentences) < self.sentence_window * 2:
                return []
            
            # Create sentence windows
            windows = []
            for i in range(len(sentences) - self.sentence_window + 1):
                window_text = " ".join([
                    sentences[i + j]['text'] 
                    for j in range(self.sentence_window)
                ])
                windows.append(window_text)
            
            # Generate embeddings
            embeddings = self.sentence_model.encode(windows)
            
            # Calculate similarities between adjacent windows
            similarities = []
            for i in range(len(embeddings) - 1):
                sim = cosine_similarity(
                    embeddings[i].reshape(1, -1),
                    embeddings[i + 1].reshape(1, -1)
                )[0][0]
                similarities.append(sim)
            
            return similarities
            
        except Exception as e:
            logger.error(f"Error calculating similarities: {e}")
            return []
    
    def _identify_topic_boundaries(self, similarities: List[float], 
                                 sentences: List[Dict[str, Any]]) -> List[float]:
        """
        Identify topic boundaries based on similarity scores
        
        Args:
            similarities: List of similarity scores
            sentences: List of sentence dictionaries
            
        Returns:
            List of boundary timestamps
        """
        try:
            import numpy as np
            
            if not similarities:
                return []
            
            # Find local minima (topic boundaries)
            boundaries = []
            
            # Use adaptive threshold
            mean_sim = np.mean(similarities)
            std_sim = np.std(similarities)
            threshold = mean_sim - (std_sim * 0.5)
            
            for i in range(1, len(similarities) - 1):
                current_sim = similarities[i]
                prev_sim = similarities[i - 1]
                next_sim = similarities[i + 1]
                
                # Check if this is a local minimum below threshold
                if (current_sim < threshold and 
                    current_sim < prev_sim and 
                    current_sim < next_sim):
                    
                    # Map back to sentence timestamp
                    sentence_idx = i + self.sentence_window
                    if sentence_idx < len(sentences):
                        boundaries.append(sentences[sentence_idx]['start'])
            
            # Remove boundaries that are too close together
            min_gap = self.config.get('min_chapter_duration', 30)
            filtered_boundaries = [boundaries[0]] if boundaries else []
            
            for boundary in boundaries[1:]:
                if boundary - filtered_boundaries[-1] >= min_gap:
                    filtered_boundaries.append(boundary)
            
            return filtered_boundaries
            
        except Exception as e:
            logger.error(f"Error identifying boundaries: {e}")
            return []
    
    def _optimize_boundaries(self, boundaries: List[float]) -> List[float]:
        """
        Optimize boundary positions based on duration constraints
        
        Args:
            boundaries: List of boundary timestamps
            
        Returns:
            Optimized boundary list
        """
        try:
            min_duration = self.config.get('min_chapter_duration', 30)
            max_duration = self.config.get('max_chapter_duration', 600)
            
            optimized = [boundaries[0]]  # Always keep first boundary
            
            for i in range(1, len(boundaries)):
                prev_boundary = optimized[-1]
                current_boundary = boundaries[i]
                duration = current_boundary - prev_boundary
                
                if duration >= min_duration:
                    # Check if duration exceeds maximum
                    if duration <= max_duration:
                        optimized.append(current_boundary)
                    else:
                        # Split long chapter
                        num_splits = int(duration / max_duration) + 1
                        split_duration = duration / num_splits
                        
                        for j in range(1, num_splits + 1):
                            split_time = prev_boundary + (j * split_duration)
                            optimized.append(split_time)
            
            return optimized
            
        except Exception as e:
            logger.error(f"Error optimizing boundaries: {e}")
            return boundaries
    
    def _extract_chapter_content(self, transcript: List[Dict[str, Any]], 
                               start_time: float, end_time: float) -> str:
        """
        Extract text content for a specific chapter time range
        
        Args:
            transcript: Full transcript
            start_time: Chapter start time
            end_time: Chapter end time
            
        Returns:
            Combined text content for the chapter
        """
        content_parts = []
        
        for segment in transcript:
            # Check if segment overlaps with chapter
            if (segment['start'] < end_time and segment['end'] > start_time):
                content_parts.append(segment['text'])
        
        return " ".join(content_parts).strip()
    
    def _generate_chapter_title(self, content: str, chapter_num: int) -> str:
        """
        Generate a meaningful chapter title from content
        
        Args:
            content: Chapter text content
            chapter_num: Chapter number
            
        Returns:
            Generated chapter title
        """
        try:
            if not content:
                return f"Chapter {chapter_num}"
            
            # Extract key phrases and topics
            keywords = self._extract_keywords(content, count=3)
            
            if keywords:
                # Create title from top keywords
                title_words = []
                for keyword in keywords:
                    if len(" ".join(title_words + [keyword])) <= self.config.get('max_title_length', 80):
                        title_words.append(keyword.title())
                
                if title_words:
                    return " & ".join(title_words)
            
            # Fallback: use first significant sentence
            sentences = content.split('.')
            for sentence in sentences:
                cleaned = sentence.strip()
                if len(cleaned) > 10 and len(cleaned) <= 60:
                    return cleaned.title()
            
            return f"Chapter {chapter_num}"
            
        except Exception as e:
            logger.warning(f"Error generating title: {e}")
            return f"Chapter {chapter_num}"
    
    def _generate_chapter_description(self, content: str) -> str:
        """
        Generate a chapter description
        
        Args:
            content: Chapter text content
            
        Returns:
            Generated description
        """
        try:
            if not content:
                return ""
            
            # Take first few sentences as description
            sentences = content.split('.')
            description_parts = []
            
            for sentence in sentences[:3]:  # Max 3 sentences
                cleaned = sentence.strip()
                if cleaned and len(" ".join(description_parts + [cleaned])) <= self.config.get('max_description_length', 200):
                    description_parts.append(cleaned)
            
            description = ". ".join(description_parts)
            if description and not description.endswith('.'):
                description += "."
            
            return description
            
        except Exception as e:
            logger.warning(f"Error generating description: {e}")
            return ""
    
    def _extract_keywords(self, content: str, count: Optional[int] = None) -> List[str]:
        """
        Extract keywords from content
        
        Args:
            content: Text content
            count: Number of keywords to return
            
        Returns:
            List of extracted keywords
        """
        try:
            import nltk
            from collections import Counter
            
            if not content:
                return []
            
            keyword_count = count or self.keyword_count
            
            # Tokenize and clean
            tokens = nltk.word_tokenize(content.lower())
            
            # Remove stopwords and short words
            from nltk.corpus import stopwords
            stop_words = set(stopwords.words('english'))
            
            # Add common filler words
            stop_words.update(['um', 'uh', 'like', 'you know', 'so', 'well', 'actually'])
            
            # Filter tokens
            filtered_tokens = [
                token for token in tokens 
                if (token.isalpha() and 
                    len(token) > 3 and 
                    token not in stop_words)
            ]
            
            # Get most common words
            word_freq = Counter(filtered_tokens)
            keywords = [word for word, _ in word_freq.most_common(keyword_count)]
            
            return keywords
            
        except Exception as e:
            logger.warning(f"Error extracting keywords: {e}")
            return []
    
    def _calculate_confidence(self, content: str, title: str) -> float:
        """
        Calculate confidence score for chapter
        
        Args:
            content: Chapter content
            title: Chapter title
            
        Returns:
            Confidence score (0.0 to 1.0)
        """
        try:
            if not content or not title:
                return 0.0
            
            # Basic confidence based on content length and coherence
            content_length_score = min(len(content) / 500, 1.0)  # Normalize to 500 chars
            
            # Title relevance (simplified)
            title_words = set(title.lower().split())
            content_words = set(content.lower().split())
            
            if title_words:
                relevance_score = len(title_words & content_words) / len(title_words)
            else:
                relevance_score = 0.0
            
            # Combined score
            confidence = (content_length_score * 0.7) + (relevance_score * 0.3)
            
            return min(confidence, 1.0)
            
        except Exception as e:
            logger.warning(f"Error calculating confidence: {e}")
            return 0.5  # Default moderate confidence
    
    def _fallback_boundaries(self, transcript: List[Dict[str, Any]]) -> List[float]:
        """
        Generate simple time-based boundaries as fallback
        
        Args:
            transcript: Transcript segments
            
        Returns:
            List of time-based boundaries
        """
        try:
            if not transcript:
                return [0.0]
            
            total_duration = transcript[-1]['end']
            target_chapters = self.config.get('target_chapter_count', 8)
            chapter_duration = total_duration / target_chapters
            
            boundaries = [i * chapter_duration for i in range(target_chapters + 1)]
            boundaries[-1] = total_duration  # Ensure last boundary is exact end
            
            return boundaries
            
        except Exception as e:
            logger.error(f"Error generating fallback boundaries: {e}")
            return [0.0]

# Test the module
if __name__ == "__main__":
    print("ContentAnalyzer module loaded successfully")