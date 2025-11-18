"""
Natural Language Processing Utilities

Helper functions for text processing, tokenization, and analysis.
"""

import logging
from typing import List, Dict, Any, Tuple, Optional
import re
from collections import Counter

logger = logging.getLogger(__name__)

class TextAnalyzer:
    """Helper class for text analysis and NLP tasks"""
    
    def __init__(self):
        """Initialize text analyzer"""
        self._initialize_nltk()
    
    def _initialize_nltk(self):
        """Initialize NLTK components"""
        try:
            import nltk
            
            # Download required NLTK data
            required_data = ['punkt', 'stopwords', 'averaged_perceptron_tagger']
            
            for dataset in required_data:
                try:
                    nltk.data.find(f'tokenizers/{dataset}')
                except LookupError:
                    try:
                        nltk.data.find(f'corpora/{dataset}')
                    except LookupError:
                        try:
                            nltk.data.find(f'taggers/{dataset}')
                        except LookupError:
                            logger.info(f"Downloading NLTK data: {dataset}")
                            nltk.download(dataset, quiet=True)
            
        except Exception as e:
            logger.warning(f"Error initializing NLTK: {e}")
    
    def extract_sentences(self, text: str) -> List[str]:
        """
        Extract sentences from text
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        try:
            import nltk
            
            # Clean text
            text = self.clean_text(text)
            
            # Tokenize into sentences
            sentences = nltk.sent_tokenize(text)
            
            # Filter out very short sentences
            filtered_sentences = [
                sent.strip() for sent in sentences 
                if len(sent.strip()) > 10
            ]
            
            return filtered_sentences
            
        except Exception as e:
            logger.error(f"Error extracting sentences: {e}")
            # Fallback to simple splitting
            return [s.strip() for s in text.split('.') if len(s.strip()) > 10]
    
    def extract_keywords(self, text: str, count: int = 5) -> List[str]:
        """
        Extract keywords from text using frequency analysis
        
        Args:
            text: Input text
            count: Number of keywords to extract
            
        Returns:
            List of keywords
        """
        try:
            import nltk
            from nltk.corpus import stopwords
            
            # Clean and tokenize
            text = self.clean_text(text.lower())
            tokens = nltk.word_tokenize(text)
            
            # Remove stopwords and short words
            stop_words = set(stopwords.words('english'))
            stop_words.update([
                'um', 'uh', 'like', 'you know', 'so', 'well', 
                'actually', 'basically', 'okay', 'right'
            ])
            
            # Filter tokens
            filtered_tokens = [
                token for token in tokens 
                if (token.isalpha() and 
                    len(token) > 3 and 
                    token not in stop_words)
            ]
            
            # Get most frequent words
            word_freq = Counter(filtered_tokens)
            keywords = [word for word, _ in word_freq.most_common(count)]
            
            return keywords
            
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            # Simple fallback
            words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
            return list(set(words))[:count]
    
    def clean_text(self, text: str) -> str:
        """
        Clean text by removing unwanted characters and normalizing
        
        Args:
            text: Input text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:]', '', text)
        
        # Remove multiple punctuation
        text = re.sub(r'[\.]{2,}', '.', text)
        text = re.sub(r'[!]{2,}', '!', text)
        text = re.sub(r'[\?]{2,}', '?', text)
        
        # Normalize spacing around punctuation
        text = re.sub(r'\s*([\.!?])\s*', r'\1 ', text)
        
        return text.strip()
    
    def calculate_text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two texts using simple word overlap
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Similarity score (0.0 to 1.0)
        """
        try:
            if not text1 or not text2:
                return 0.0
            
            # Simple word-based similarity
            words1 = set(self.clean_text(text1.lower()).split())
            words2 = set(self.clean_text(text2.lower()).split())
            
            if not words1 or not words2:
                return 0.0
            
            # Jaccard similarity
            intersection = len(words1 & words2)
            union = len(words1 | words2)
            
            similarity = intersection / union if union > 0 else 0.0
            
            return similarity
            
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return 0.0
    
    def summarize_text(self, text: str, max_sentences: int = 3) -> str:
        """
        Create a simple summary of text
        
        Args:
            text: Input text
            max_sentences: Maximum number of sentences in summary
            
        Returns:
            Summary text
        """
        try:
            sentences = self.extract_sentences(text)
            
            if len(sentences) <= max_sentences:
                return text
            
            # Simple approach: take first few sentences
            # In a real implementation, you'd use more sophisticated summarization
            summary_sentences = sentences[:max_sentences]
            
            return '. '.join(summary_sentences) + '.'
            
        except Exception as e:
            logger.error(f"Error summarizing text: {e}")
            # Fallback: truncate text
            if len(text) > 200:
                return text[:200] + "..."
            return text
    
    def detect_topic_shift(self, text_segments: List[str], 
                          threshold: float = 0.3) -> List[bool]:
        """
        Detect topic shifts between text segments
        
        Args:
            text_segments: List of text segments
            threshold: Similarity threshold for topic shift
            
        Returns:
            List of booleans indicating topic shifts
        """
        try:
            if len(text_segments) < 2:
                return [False] * len(text_segments)
            
            topic_shifts = [False]  # First segment is never a shift
            
            for i in range(1, len(text_segments)):
                prev_segment = text_segments[i-1]
                curr_segment = text_segments[i]
                
                similarity = self.calculate_text_similarity(prev_segment, curr_segment)
                
                # If similarity is below threshold, it's a topic shift
                is_shift = similarity < threshold
                topic_shifts.append(is_shift)
            
            return topic_shifts
            
        except Exception as e:
            logger.error(f"Error detecting topic shifts: {e}")
            return [False] * len(text_segments)
    
    def extract_phrases(self, text: str, min_length: int = 2, 
                       max_length: int = 4) -> List[str]:
        """
        Extract meaningful phrases from text
        
        Args:
            text: Input text
            min_length: Minimum phrase length in words
            max_length: Maximum phrase length in words
            
        Returns:
            List of phrases
        """
        try:
            import nltk
            from nltk.corpus import stopwords
            
            # Clean and tokenize
            text = self.clean_text(text)
            words = nltk.word_tokenize(text.lower())
            
            # POS tagging to identify noun phrases
            pos_tags = nltk.pos_tag(words)
            
            # Extract noun phrases (simple approach)
            phrases = []
            current_phrase = []
            
            for word, pos in pos_tags:
                if pos.startswith('NN') or pos.startswith('JJ'):
                    current_phrase.append(word)
                else:
                    if min_length <= len(current_phrase) <= max_length:
                        phrase = ' '.join(current_phrase)
                        if len(phrase) > 5:  # Minimum character length
                            phrases.append(phrase)
                    current_phrase = []
            
            # Handle last phrase
            if min_length <= len(current_phrase) <= max_length:
                phrase = ' '.join(current_phrase)
                if len(phrase) > 5:
                    phrases.append(phrase)
            
            # Remove duplicates while preserving order
            unique_phrases = []
            seen = set()
            for phrase in phrases:
                if phrase not in seen:
                    unique_phrases.append(phrase)
                    seen.add(phrase)
            
            return unique_phrases[:10]  # Return top 10 phrases
            
        except Exception as e:
            logger.error(f"Error extracting phrases: {e}")
            # Simple fallback
            words = text.split()
            phrases = []
            for i in range(len(words) - 1):
                phrase = f"{words[i]} {words[i+1]}"
                if len(phrase) > 5:
                    phrases.append(phrase)
            return list(set(phrases))[:10]

def preprocess_transcript(transcript_segments: List[Dict[str, Any]]) -> str:
    """
    Preprocess transcript segments into clean text
    
    Args:
        transcript_segments: List of transcript segments with text and timestamps
        
    Returns:
        Combined and cleaned text
    """
    try:
        analyzer = TextAnalyzer()
        
        # Combine all text
        combined_text = " ".join([
            segment.get('text', '') for segment in transcript_segments
        ])
        
        # Clean text
        cleaned_text = analyzer.clean_text(combined_text)
        
        return cleaned_text
        
    except Exception as e:
        logger.error(f"Error preprocessing transcript: {e}")
        return ""

def analyze_transcript_quality(transcript_segments: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze the quality of transcript segments
    
    Args:
        transcript_segments: List of transcript segments
        
    Returns:
        Dictionary with quality metrics
    """
    try:
        if not transcript_segments:
            return {'quality_score': 0.0, 'issues': ['No transcript segments']}
        
        total_segments = len(transcript_segments)
        total_confidence = sum(seg.get('confidence', 0.0) for seg in transcript_segments)
        avg_confidence = total_confidence / total_segments
        
        # Check for common issues
        issues = []
        
        # Very low confidence segments
        low_confidence_count = sum(
            1 for seg in transcript_segments 
            if seg.get('confidence', 0.0) < -0.5
        )
        
        if low_confidence_count > total_segments * 0.3:
            issues.append("High number of low-confidence segments")
        
        # Very short segments
        short_segments = sum(
            1 for seg in transcript_segments
            if len(seg.get('text', '')) < 10
        )
        
        if short_segments > total_segments * 0.4:
            issues.append("Many short text segments")
        
        # Calculate overall quality score
        confidence_score = max(0, min(1, (avg_confidence + 1) / 2))  # Normalize to 0-1
        length_score = 1.0 - (short_segments / total_segments)
        
        quality_score = (confidence_score * 0.7) + (length_score * 0.3)
        
        return {
            'quality_score': quality_score,
            'average_confidence': avg_confidence,
            'total_segments': total_segments,
            'low_confidence_segments': low_confidence_count,
            'short_segments': short_segments,
            'issues': issues
        }
        
    except Exception as e:
        logger.error(f"Error analyzing transcript quality: {e}")
        return {'quality_score': 0.0, 'error': str(e)}

# Test functions
if __name__ == "__main__":
    print("NLP Utils module loaded successfully")
    
    # Test text analyzer
    analyzer = TextAnalyzer()
    
    sample_text = "This is a sample text for testing. It contains multiple sentences. We want to extract keywords and sentences."
    
    print(f"Sample text: {sample_text}")
    print(f"Sentences: {analyzer.extract_sentences(sample_text)}")
    print(f"Keywords: {analyzer.extract_keywords(sample_text, 3)}")
    print(f"Cleaned: {analyzer.clean_text(sample_text)}")