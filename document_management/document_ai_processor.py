import os
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import hashlib
import re
from collections import Counter
import numpy as np

class DocumentProcessor:
    """Advanced document processing and AI analysis"""
    
    def __init__(self):
        self.text_patterns = self.load_text_patterns()
        self.category_models = self.load_category_models()
        self.tag_dictionary = self.load_tag_dictionary()
    
    def load_text_patterns(self) -> Dict:
        """Load text patterns for document classification"""
        return {
            'contracts': [
                r'\b(agreement|contract|terms and conditions|party|parties)\b',
                r'\b(whereas|herein|hereinafter|party of the first part)\b',
                r'\b(signature|execute|binding|legal)\b',
                r'\b(consideration|covenant|warranty)\b'
            ],
            'invoices': [
                r'\b(invoice|bill|payment|amount due|total)\b',
                r'\b(tax|vat|subtotal|discount)\b',
                r'\b(due date|payment terms|remit to)\b',
                r'\$\d+\.\d{2}|\$\d+|amount:\s*\$',
                r'\b(qty|quantity|unit price|line total)\b'
            ],
            'reports': [
                r'\b(executive summary|analysis|findings|conclusion)\b',
                r'\b(recommendation|methodology|data|statistics)\b',
                r'\b(quarterly|annual|monthly|report)\b',
                r'\b(performance|metrics|kpi|dashboard)\b'
            ],
            'presentations': [
                r'\b(slide|presentation|deck|agenda)\b',
                r'\b(overview|objective|next steps)\b',
                r'\b(meeting|conference|discussion)\b'
            ],
            'legal': [
                r'\b(pursuant to|in accordance with|legal notice)\b',
                r'\b(jurisdiction|court|law|regulation)\b',
                r'\b(plaintiff|defendant|litigation)\b'
            ],
            'financial': [
                r'\b(budget|forecast|revenue|profit|loss)\b',
                r'\b(balance sheet|income statement|cash flow)\b',
                r'\b(assets|liabilities|equity|roi)\b'
            ]
        }
    
    def load_category_models(self) -> Dict:
        """Load pre-trained category models (simplified version)"""
        return {
            'contracts': {
                'keywords': ['agreement', 'contract', 'terms', 'party', 'signature'],
                'weight': 1.0,
                'patterns': ['legal_language', 'signature_block', 'parties_section']
            },
            'invoices': {
                'keywords': ['invoice', 'bill', 'payment', 'amount', 'total', 'due'],
                'weight': 1.2,
                'patterns': ['currency_amounts', 'line_items', 'payment_terms']
            },
            'reports': {
                'keywords': ['report', 'analysis', 'summary', 'findings', 'data'],
                'weight': 0.8,
                'patterns': ['executive_summary', 'data_tables', 'conclusions']
            }
        }
    
    def load_tag_dictionary(self) -> Dict:
        """Load comprehensive tag dictionary"""
        return {
            'business_functions': {
                'hr': ['employee', 'staff', 'human resources', 'payroll', 'benefits'],
                'finance': ['financial', 'accounting', 'budget', 'expense', 'revenue'],
                'legal': ['legal', 'compliance', 'regulation', 'policy', 'law'],
                'marketing': ['marketing', 'campaign', 'promotion', 'brand', 'customer'],
                'operations': ['operations', 'process', 'workflow', 'procedure', 'manual'],
                'sales': ['sales', 'client', 'customer', 'deal', 'proposal', 'quote']
            },
            'document_types': {
                'confidential': ['confidential', 'private', 'restricted', 'classified'],
                'draft': ['draft', 'preliminary', 'review', 'wip', 'work in progress'],
                'final': ['final', 'approved', 'signed', 'executed', 'completed'],
                'template': ['template', 'form', 'blank', 'sample', 'example']
            },
            'time_sensitivity': {
                'urgent': ['urgent', 'asap', 'immediate', 'priority', 'rush'],
                'deadline': ['deadline', 'due', 'expires', 'time-sensitive'],
                'archived': ['archived', 'historical', 'old', 'legacy']
            },
            'compliance': {
                'gdpr': ['gdpr', 'data protection', 'privacy', 'personal data'],
                'sox': ['sox', 'sarbanes oxley', 'financial reporting'],
                'iso': ['iso', 'standard', 'certification', 'quality']
            }
        }
    
    def extract_metadata(self, file_path: str, text_content: str) -> Dict:
        """Extract comprehensive metadata from document"""
        metadata = {
            'word_count': len(text_content.split()),
            'character_count': len(text_content),
            'line_count': len(text_content.split('\n')),
            'paragraphs': len([p for p in text_content.split('\n\n') if p.strip()]),
            'language': self.detect_language(text_content),
            'readability_score': self.calculate_readability(text_content),
            'complexity_score': self.calculate_complexity(text_content),
            'entities': self.extract_entities(text_content),
            'dates': self.extract_dates(text_content),
            'amounts': self.extract_amounts(text_content),
            'emails': self.extract_emails(text_content),
            'phones': self.extract_phone_numbers(text_content)
        }
        
        return metadata
    
    def detect_language(self, text: str) -> str:
        """Simple language detection (English default)"""
        # In a production environment, use langdetect or similar
        if len(text.split()) < 10:
            return 'unknown'
        
        english_indicators = ['the', 'and', 'is', 'in', 'to', 'of', 'a', 'that', 'it', 'with']
        words = text.lower().split()
        english_score = sum(1 for word in words if word in english_indicators) / len(words)
        
        return 'english' if english_score > 0.1 else 'other'
    
    def calculate_readability(self, text: str) -> float:
        """Calculate readability score (simplified Flesch-Kincaid)"""
        if not text.strip():
            return 0.0
        
        words = text.split()
        sentences = text.split('.')
        syllables = sum(self.count_syllables(word) for word in words)
        
        if len(sentences) == 0 or len(words) == 0:
            return 0.0
        
        avg_sentence_length = len(words) / len(sentences)
        avg_syllables_per_word = syllables / len(words)
        
        # Simplified Flesch Reading Ease score
        score = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
        return max(0, min(100, score))
    
    def count_syllables(self, word: str) -> int:
        """Count syllables in a word (approximation)"""
        word = word.lower()
        count = 0
        vowels = "aeiouy"
        
        if word[0] in vowels:
            count += 1
        
        for index in range(1, len(word)):
            if word[index] in vowels and word[index - 1] not in vowels:
                count += 1
        
        if word.endswith("e"):
            count -= 1
        
        if count == 0:
            count += 1
            
        return count
    
    def calculate_complexity(self, text: str) -> float:
        """Calculate document complexity score"""
        if not text.strip():
            return 0.0
        
        words = text.split()
        if not words:
            return 0.0
        
        # Factors that increase complexity
        long_words = sum(1 for word in words if len(word) > 6)
        technical_terms = sum(1 for word in words if self.is_technical_term(word))
        punctuation_density = sum(1 for char in text if char in '.,;:!?') / len(text)
        
        complexity = (
            (long_words / len(words)) * 0.4 +
            (technical_terms / len(words)) * 0.4 +
            punctuation_density * 0.2
        )
        
        return min(1.0, complexity)
    
    def is_technical_term(self, word: str) -> bool:
        """Check if word is a technical term"""
        technical_patterns = [
            r'[A-Z]{2,}',  # Acronyms
            r'\w+[_-]\w+',  # Compound terms with separators
            r'\w*tech\w*',  # Technology-related terms
            r'\w*spec\w*',  # Specification-related terms
        ]
        
        return any(re.search(pattern, word, re.IGNORECASE) for pattern in technical_patterns)
    
    def extract_entities(self, text: str) -> Dict:
        """Extract named entities from text"""
        entities = {
            'organizations': [],
            'persons': [],
            'locations': [],
            'dates': [],
            'amounts': []
        }
        
        # Simple pattern-based extraction (in production, use spaCy or similar)
        
        # Organizations (simplified - look for Inc, Corp, LLC, etc.)
        org_pattern = r'\b[A-Z][a-zA-Z\s&]+(?:Inc|Corp|LLC|Ltd|Company|Co)\b'
        entities['organizations'] = re.findall(org_pattern, text)
        
        # Person names (very simplified - proper nouns before titles)
        person_pattern = r'\b[A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+(?:Jr|Sr|III|IV))?\b'
        potential_persons = re.findall(person_pattern, text)
        entities['persons'] = [name for name in potential_persons if not self.is_likely_organization(name)]
        
        # Locations (cities, states - simplified)
        location_pattern = r'\b[A-Z][a-z]+,\s*[A-Z]{2}\b'  # City, ST format
        entities['locations'] = re.findall(location_pattern, text)
        
        return entities
    
    def is_likely_organization(self, name: str) -> bool:
        """Check if a name is likely an organization rather than a person"""
        org_indicators = ['Department', 'Division', 'Office', 'Bureau', 'Agency', 'Institute']
        return any(indicator in name for indicator in org_indicators)
    
    def extract_dates(self, text: str) -> List[str]:
        """Extract dates from text"""
        date_patterns = [
            r'\b\d{1,2}/\d{1,2}/\d{4}\b',  # MM/DD/YYYY
            r'\b\d{4}-\d{2}-\d{2}\b',      # YYYY-MM-DD
            r'\b\d{1,2}-\d{1,2}-\d{4}\b',  # MM-DD-YYYY
            r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b'  # Month DD, YYYY
        ]
        
        dates = []
        for pattern in date_patterns:
            dates.extend(re.findall(pattern, text, re.IGNORECASE))
        
        return list(set(dates))
    
    def extract_amounts(self, text: str) -> List[str]:
        """Extract monetary amounts from text"""
        amount_patterns = [
            r'\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?',  # $1,234.56
            r'\$\d+(?:\.\d{2})?',                  # $123.45
            r'\b\d{1,3}(?:,\d{3})*(?:\.\d{2})?\s*dollars?\b',  # 1,234.56 dollars
        ]
        
        amounts = []
        for pattern in amount_patterns:
            amounts.extend(re.findall(pattern, text, re.IGNORECASE))
        
        return list(set(amounts))
    
    def extract_emails(self, text: str) -> List[str]:
        """Extract email addresses from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return list(set(re.findall(email_pattern, text)))
    
    def extract_phone_numbers(self, text: str) -> List[str]:
        """Extract phone numbers from text"""
        phone_patterns = [
            r'\(\d{3}\)\s*\d{3}-\d{4}',  # (123) 456-7890
            r'\d{3}-\d{3}-\d{4}',        # 123-456-7890
            r'\d{3}\.\d{3}\.\d{4}',      # 123.456.7890
            r'\d{10}',                   # 1234567890
        ]
        
        phones = []
        for pattern in phone_patterns:
            phones.extend(re.findall(pattern, text))
        
        return list(set(phones))
    
    def advanced_categorization(self, filename: str, text_content: str, basic_metadata: Dict) -> Dict:
        """Advanced AI-powered categorization with confidence scoring"""
        
        # Initialize category scores
        category_scores = {}
        for category in self.category_models:
            category_scores[category] = 0.0
        
        text_lower = text_content.lower()
        filename_lower = filename.lower()
        
        # Pattern matching with weights
        for category, patterns in self.text_patterns.items():
            pattern_score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, text_content, re.IGNORECASE))
                pattern_score += matches * 10  # Weight pattern matches
            
            category_scores[category] = category_scores.get(category, 0) + pattern_score
        
        # Keyword matching
        for category, model in self.category_models.items():
            keyword_score = 0
            for keyword in model['keywords']:
                if keyword in text_lower or keyword in filename_lower:
                    keyword_score += model['weight'] * 15
            
            category_scores[category] = category_scores.get(category, 0) + keyword_score
        
        # Metadata-based scoring
        word_count = basic_metadata.get('word_count', 0)
        if word_count > 1000:  # Long documents more likely to be reports
            category_scores['reports'] = category_scores.get('reports', 0) + 5
        
        # File extension hints
        file_ext = Path(filename).suffix.lower()
        if file_ext == '.pdf':
            category_scores['contracts'] = category_scores.get('contracts', 0) + 5
            category_scores['reports'] = category_scores.get('reports', 0) + 5
        elif file_ext in ['.ppt', '.pptx']:
            category_scores['presentations'] = category_scores.get('presentations', 0) + 20
        
        # Determine best category
        if not any(score > 0 for score in category_scores.values()):
            return {'category': 'other', 'confidence': 0.3, 'all_scores': category_scores}
        
        best_category = max(category_scores.items(), key=lambda x: x[1])
        total_score = sum(category_scores.values())
        confidence = min(best_category[1] / max(total_score, 1), 1.0)
        
        # Adjust confidence based on text length and quality
        if word_count < 50:
            confidence *= 0.7  # Lower confidence for very short documents
        
        return {
            'category': best_category[0],
            'confidence': confidence,
            'all_scores': category_scores
        }
    
    def generate_smart_tags(self, filename: str, text_content: str, category: str, metadata: Dict) -> List[str]:
        """Generate intelligent tags based on comprehensive analysis"""
        tags = set()
        
        # Add category as primary tag
        tags.add(category)
        
        text_lower = text_content.lower()
        filename_lower = filename.lower()
        combined_text = f"{filename_lower} {text_lower}"
        
        # Business function tags
        for function, keywords in self.tag_dictionary['business_functions'].items():
            if any(keyword in combined_text for keyword in keywords):
                tags.add(function)
        
        # Document type tags
        for doc_type, keywords in self.tag_dictionary['document_types'].items():
            if any(keyword in combined_text for keyword in keywords):
                tags.add(doc_type)
        
        # Time sensitivity tags
        for sensitivity, keywords in self.tag_dictionary['time_sensitivity'].items():
            if any(keyword in combined_text for keyword in keywords):
                tags.add(sensitivity)
        
        # Compliance tags
        for compliance_type, keywords in self.tag_dictionary['compliance'].items():
            if any(keyword in combined_text for keyword in keywords):
                tags.add(f"compliance_{compliance_type}")
        
        # Size-based tags
        word_count = metadata.get('word_count', 0)
        if word_count > 5000:
            tags.add('long_document')
        elif word_count < 100:
            tags.add('brief_document')
        
        # Complexity-based tags
        complexity = metadata.get('complexity_score', 0)
        if complexity > 0.7:
            tags.add('technical')
        elif complexity < 0.3:
            tags.add('simple')
        
        # Content-based tags
        if metadata.get('amounts'):
            tags.add('financial_content')
        
        if metadata.get('emails'):
            tags.add('contact_info')
        
        if metadata.get('dates'):
            tags.add('time_bound')
        
        # Entity-based tags
        entities = metadata.get('entities', {})
        if entities.get('organizations'):
            tags.add('multi_party')
        
        if entities.get('persons'):
            tags.add('person_referenced')
        
        # Language and readability tags
        if metadata.get('language') == 'english':
            tags.add('english')
        
        readability = metadata.get('readability_score', 0)
        if readability > 60:
            tags.add('readable')
        elif readability < 30:
            tags.add('complex_text')
        
        # Date-based tags
        current_year = datetime.now().year
        if str(current_year) in text_content:
            tags.add('current_year')
        elif str(current_year - 1) in text_content:
            tags.add('previous_year')
        
        return list(tags)
    
    def calculate_document_similarity(self, doc1_text: str, doc2_text: str) -> float:
        """Calculate similarity between two documents"""
        # Simple word-based similarity (in production, use TF-IDF or embeddings)
        words1 = set(doc1_text.lower().split())
        words2 = set(doc2_text.lower().split())
        
        if not words1 and not words2:
            return 1.0
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def detect_duplicates(self, text_content: str, existing_documents: List[Dict]) -> List[Dict]:
        """Detect potential duplicate documents"""
        duplicates = []
        
        for doc in existing_documents:
            similarity = self.calculate_document_similarity(text_content, doc.get('extracted_text', ''))
            if similarity > 0.8:  # Threshold for considering documents similar
                duplicates.append({
                    'document_id': doc['id'],
                    'filename': doc['original_filename'],
                    'similarity': similarity
                })
        
        return duplicates
    
    def generate_summary(self, text_content: str, max_sentences: int = 3) -> str:
        """Generate a brief summary of the document"""
        if not text_content or len(text_content.split()) < 50:
            return "Document too short to summarize."
        
        sentences = [s.strip() for s in text_content.split('.') if s.strip()]
        
        if len(sentences) <= max_sentences:
            return text_content[:200] + "..."
        
        # Simple extractive summarization - take first and some middle sentences
        summary_sentences = []
        summary_sentences.append(sentences[0])  # First sentence
        
        if len(sentences) > 2:
            mid_idx = len(sentences) // 2
            summary_sentences.append(sentences[mid_idx])  # Middle sentence
        
        if len(sentences) > 1:
            summary_sentences.append(sentences[-1])  # Last sentence
        
        return '. '.join(summary_sentences[:max_sentences]) + '.'
    
    def process_document_advanced(self, filename: str, text_content: str, existing_docs: List[Dict] = None) -> Dict:
        """Complete advanced document processing pipeline"""
        
        # Extract comprehensive metadata
        metadata = self.extract_metadata(filename, text_content)
        
        # Advanced categorization
        categorization = self.advanced_categorization(filename, text_content, metadata)
        
        # Generate smart tags
        tags = self.generate_smart_tags(
            filename, text_content, categorization['category'], metadata
        )
        
        # Generate summary
        summary = self.generate_summary(text_content)
        
        # Detect duplicates if existing documents provided
        duplicates = []
        if existing_docs:
            duplicates = self.detect_duplicates(text_content, existing_docs)
        
        return {
            'category': categorization['category'],
            'confidence': categorization['confidence'],
            'category_scores': categorization['all_scores'],
            'tags': tags,
            'metadata': metadata,
            'summary': summary,
            'duplicates': duplicates,
            'processing_timestamp': datetime.now().isoformat()
        }

# Utility functions for integration
def create_document_processor():
    """Factory function to create document processor"""
    return DocumentProcessor()

def process_uploaded_document(filename: str, text_content: str) -> Dict:
    """Convenience function for processing uploaded documents"""
    processor = DocumentProcessor()
    return processor.process_document_advanced(filename, text_content)
