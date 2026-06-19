"""
Generic job scraper framework
Base class for all job scrapers
"""

import logging
from typing import List, Dict, Optional
from datetime import datetime
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class BaseJobScraper(ABC):
    """
    Abstract base class for all job scrapers
    """
    
    def __init__(self, source_name: str = "generic"):
        self.source_name = source_name
        self.source_url = None
        self.timeout = 10
        
    @abstractmethod
    def scrape(self) -> List[Dict]:
        """
        Scrape jobs from the source
        
        Returns:
            List of job dictionaries with keys:
            - title: str
            - company_id: UUID (optional, can be matched/created)
            - description: str
            - location: str
            - salary_min: float (optional)
            - salary_max: float (optional)
            - job_type: str (full-time, part-time, contract, internship)
            - industry: str (optional)
            - source_url: str
        """
        pass
    
    def _parse_salary(self, salary_text: str) -> tuple:
        """
        Parse salary from text
        
        Returns:
            (min_salary, max_salary) as floats
        """
        
        if not salary_text:
            return None, None
        
        salary_text = salary_text.lower().strip()
        
        try:
            import re
            
            # Find all numbers in the text
            numbers = re.findall(r'\d+(?:,\d+)*(?:\.\d+)?', salary_text)
            
            if len(numbers) == 2:
                min_sal = float(numbers[0].replace(',', ''))
                max_sal = float(numbers[1].replace(',', ''))
                return min_sal, max_sal
            elif len(numbers) == 1:
                sal = float(numbers[0].replace(',', ''))
                return sal, None
            
        except Exception as e:
            logger.warning(f"Error parsing salary: {e}")
        
        return None, None
    
    def _get_job_type(self, text: str) -> str:
        """
        Infer job type from text
        """
        
        text_lower = text.lower()
        
        if 'internship' in text_lower or 'intern' in text_lower:
            return 'internship'
        elif 'part-time' in text_lower or 'part time' in text_lower:
            return 'part-time'
        elif 'contract' in text_lower:
            return 'contract'
        else:
            return 'full-time'  # Default
    
    def _standardize_location(self, location: str) -> str:
        """
        Standardize location format
        """
        
        if not location:
            return None
        
        # Clean up
        location = location.strip().title()
        
        # Add country if not present
        if 'ghana' not in location.lower():
            location += ', Ghana'
        
        return location
    
    def _sanitize_text(self, text: str) -> str:
        """
        Clean and sanitize text
        """
        
        if not text:
            return None
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Limit description length
        if len(text) > 5000:
            text = text[:5000] + '...'
        
        return text


class GenericJobScraper(BaseJobScraper):
    """
    Generic job scraper using web scraping
    Serves as a template for specific scrapers
    """
    
    def __init__(self, source: str = 'generic'):
        super().__init__(source)
        self.source_url = "https://jobs.example.com"  # Placeholder
    
    def scrape(self) -> List[Dict]:
        """
        Scrape jobs from generic source
        """
        
        logger.info(f"Starting generic job scrape from {self.source_url}")
        
        jobs = []
        
        try:
            # In production, would use requests + BeautifulSoup to scrape
            # For now, return demo data
            
            demo_jobs = [
                {
                    "title": "Python Developer",
                    "company_name": "TechCorp Ghana",
                    "description": "We are hiring experienced Python developers to join our growing team. "
                                  "You will work on scalable backend systems and APIs. "
                                  "Requirements: 3+ years Python, FastAPI/Django, PostgreSQL.",
                    "location": "Accra, Ghana",
                    "salary_text": "3000 - 5000 GHS",
                    "job_type": "full-time",
                    "industry": "Technology",
                    "source_url": "https://jobs.example.com/python-dev-1"
                },
                {
                    "title": "React Frontend Engineer",
                    "company_name": "WebServices Ltd",
                    "description": "Join our frontend team building modern web applications. "
                                  "Must have: React, TypeScript, Next.js. Nice to have: GraphQL.",
                    "location": "Kumasi, Ghana",
                    "salary_text": "2500 - 4000 GHS",
                    "job_type": "full-time",
                    "industry": "Technology",
                    "source_url": "https://jobs.example.com/react-dev-1"
                },
                {
                    "title": "Data Scientist",
                    "company_name": "Analytics Plus",
                    "description": "Looking for data science expert. Skills needed: Python, Pandas, scikit-learn, "
                                  "machine learning, statistical analysis.",
                    "location": "Takoradi, Ghana",
                    "salary_text": "4000 - 6000 GHS",
                    "job_type": "full-time",
                    "industry": "Data & Analytics",
                    "source_url": "https://jobs.example.com/data-sci-1"
                },
                {
                    "title": "DevOps Engineer",
                    "company_name": "CloudFirst Inc",
                    "description": "DevOps engineer needed for AWS infrastructure management. "
                                  "Requirements: Docker, Kubernetes, CI/CD, Terraform.",
                    "location": "Accra, Ghana",
                    "salary_text": "3500 - 5500 GHS",
                    "job_type": "full-time",
                    "industry": "Technology",
                    "source_url": "https://jobs.example.com/devops-1"
                },
                {
                    "title": "UX/UI Designer",
                    "company_name": "Design Studio",
                    "description": "Creative UX/UI designer for mobile and web projects. "
                                  "Skills: Figma, user research, wireframing, prototyping.",
                    "location": "Accra, Ghana",
                    "salary_text": "2000 - 3500 GHS",
                    "job_type": "full-time",
                    "industry": "Design",
                    "source_url": "https://jobs.example.com/uxui-1"
                },
            ]
            
            # Parse demo jobs
            for job_data in demo_jobs:
                parsed_job = self._parse_job(job_data)
                jobs.append(parsed_job)
            
            logger.info(f"Scraped {len(jobs)} jobs from generic source")
            
        except Exception as e:
            logger.error(f"Error scraping jobs: {e}")
        
        return jobs
    
    def _parse_job(self, job_data: Dict) -> Dict:
        """
        Parse raw job data into standardized format
        """
        
        salary_min, salary_max = self._parse_salary(job_data.get('salary_text', ''))
        
        parsed = {
            'title': job_data.get('title'),
            'company_name': job_data.get('company_name'),
            'description': self._sanitize_text(job_data.get('description')),
            'location': self._standardize_location(job_data.get('location')),
            'salary_min': salary_min,
            'salary_max': salary_max,
            'salary_currency': 'GHS',
            'job_type': self._get_job_type(job_data.get('description', '')),
            'industry': job_data.get('industry'),
            'source_url': job_data.get('source_url'),
            'posted_date': datetime.utcnow(),
        }
        
        return parsed


class LinkedInJobScraper(BaseJobScraper):
    """
    LinkedIn-specific job scraper
    """
    
    def __init__(self):
        super().__init__('linkedin')
        self.source_url = "https://linkedin.com/jobs"
    
    def scrape(self) -> List[Dict]:
        """
        Scrape jobs from LinkedIn
        
        Note: LinkedIn has terms of service restrictions on scraping.
        This implementation falls back to generic scraper.
        """
        
        logger.info("LinkedIn scraper called (using generic scraper as fallback)")
        
        # Use generic scraper for now
        generic = GenericJobScraper('linkedin')
        return generic.scrape()


class HubtelJobScraper(BaseJobScraper):
    """
    Hubtel job board scraper
    """
    
    def __init__(self):
        super().__init__('hubtel')
        self.source_url = "https://hubtel.com/jobs"  # Placeholder
    
    def scrape(self) -> List[Dict]:
        """
        Scrape jobs from Hubtel job board
        """
        
        logger.info("Hubtel scraper called (using generic scraper as fallback)")
        
        generic = GenericJobScraper('hubtel')
        return generic.scrape()


class JumiaJobScraper(BaseJobScraper):
    """
    Jumia jobs scraper
    """
    
    def __init__(self):
        super().__init__('jumia')
        self.source_url = "https://jumia.com/jobs"  # Placeholder
    
    def scrape(self) -> List[Dict]:
        """
        Scrape jobs from Jumia
        """
        
        logger.info("Jumia scraper called (using generic scraper as fallback)")
        
        generic = GenericJobScraper('jumia')
        return generic.scrape()
