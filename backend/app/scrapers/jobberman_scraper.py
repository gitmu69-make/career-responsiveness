"""
JobberMaNgh Ghana job scraper
Scrapes job postings from https://jobberman.com.gh/
"""

import logging
import re
from typing import List, Dict, Optional
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from .generic_job_scraper import BaseJobScraper

logger = logging.getLogger(__name__)


class JobberManScraper(BaseJobScraper):
    """
    Scraper for JobberMaNgh Ghana jobs portal
    Extracts job listings with details like title, description, location, salary, etc.
    """
    
    def __init__(self):
        super().__init__(source_name="jobberman")
        self.base_url = "https://jobberman.com.gh"
        self.jobs_url = f"{self.base_url}/jobs"
        self.timeout = 15
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape(self, page: int = 1, limit: int = 50) -> List[Dict]:
        """
        Scrape jobs from JobberMaNgh
        
        Args:
            page: Page number to scrape (default 1)
            limit: Max number of jobs to return (default 50)
        
        Returns:
            List of job dictionaries
        """
        
        try:
            logger.info(f"Scraping JobberMaNgh page {page}...")
            
            # Build URL with page parameter
            url = f"{self.jobs_url}?page={page}"
            
            # Fetch page
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find job listings
            jobs = []
            job_cards = soup.find_all('div', class_=['job-card', 'job-item', 'job-listing'])
            
            if not job_cards:
                # Try alternative selector
                job_cards = soup.find_all('article', class_='job')
            
            if not job_cards:
                # Try another alternative
                job_cards = soup.find_all('li', class_='job-item')
            
            logger.info(f"Found {len(job_cards)} job cards on page {page}")
            
            for i, card in enumerate(job_cards):
                if len(jobs) >= limit:
                    break
                
                try:
                    job = self._parse_job_card(card, page)
                    if job:
                        jobs.append(job)
                except Exception as e:
                    logger.warning(f"Error parsing job card {i}: {e}")
                    continue
            
            logger.info(f"Successfully scraped {len(jobs)} jobs from page {page}")
            return jobs
            
        except requests.RequestException as e:
            logger.error(f"Network error scraping JobberMaNgh: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error scraping JobberMaNgh: {e}")
            return []
    
    def _parse_job_card(self, card, page: int) -> Optional[Dict]:
        """
        Parse individual job card
        
        Returns:
            Job dictionary or None if parsing fails
        """
        
        try:
            job = {}
            
            # Extract job title
            title_elem = card.find('h2', class_='job-title') or card.find('a', class_='job-title')
            if not title_elem:
                title_elem = card.find('h3') or card.find('a')
            
            job['title'] = title_elem.get_text(strip=True) if title_elem else None
            if not job['title']:
                return None
            
            # Extract company name
            company_elem = card.find('span', class_='company-name') or card.find('div', class_='company')
            job['company'] = company_elem.get_text(strip=True) if company_elem else "Unknown"
            
            # Extract job link
            link_elem = card.find('a', href=True)
            job['source_url'] = link_elem['href'] if link_elem else f"{self.base_url}"
            
            # Make URL absolute if relative
            if job['source_url'].startswith('/'):
                job['source_url'] = f"{self.base_url}{job['source_url']}"
            
            # Extract location
            location_elem = card.find('span', class_=['location', 'job-location'])
            job['location'] = location_elem.get_text(strip=True) if location_elem else "Ghana"
            
            # Extract job type
            job_type_elem = card.find('span', class_=['job-type', 'employment-type'])
            job_type_text = job_type_elem.get_text(strip=True).lower() if job_type_elem else "full-time"
            job['job_type'] = self._parse_job_type(job_type_text)
            
            # Extract salary (if available)
            salary_elem = card.find('span', class_=['salary', 'job-salary'])
            salary_text = salary_elem.get_text(strip=True) if salary_elem else None
            
            if salary_text:
                min_sal, max_sal = self._parse_salary(salary_text)
                job['salary_min'] = min_sal
                job['salary_max'] = max_sal
            else:
                job['salary_min'] = None
                job['salary_max'] = None
            
            # Extract brief description
            desc_elem = card.find('p', class_=['description', 'job-excerpt'])
            job['description'] = desc_elem.get_text(strip=True) if desc_elem else ""
            
            # Extract industry/category
            category_elem = card.find('span', class_=['category', 'industry'])
            job['industry'] = category_elem.get_text(strip=True) if category_elem else "Technology"
            
            # Add metadata
            job['source'] = "JobberMaNgh"
            job['scraped_at'] = datetime.utcnow().isoformat()
            job['page'] = page
            
            return job
            
        except Exception as e:
            logger.warning(f"Error parsing job card: {e}")
            return None
    
    def _parse_job_type(self, job_type_text: str) -> str:
        """
        Standardize job type
        
        Maps various job type labels to standard types:
        - full-time, part-time, contract, internship
        """
        
        job_type_lower = job_type_text.lower().strip()
        
        # Exact matches
        if 'full' in job_type_lower and 'time' in job_type_lower:
            return 'full-time'
        elif 'part' in job_type_lower and 'time' in job_type_lower:
            return 'part-time'
        elif 'contract' in job_type_lower:
            return 'contract'
        elif 'intern' in job_type_lower:
            return 'internship'
        elif 'temporary' in job_type_lower or 'temp' in job_type_lower:
            return 'contract'
        
        # Default
        return 'full-time'
    
    def _parse_salary(self, salary_text: str) -> tuple:
        """
        Parse salary from text
        Handles formats like:
        - "GHS 2,000 - GHS 5,000"
        - "₵2000-5000"
        - "2000 - 5000"
        
        Returns:
            (min_salary, max_salary) as floats or (None, None)
        """
        
        try:
            # Remove currency symbols
            salary_clean = re.sub(r'[^\d\-\,\.\s]', '', salary_text)
            
            # Split by dash or hyphen
            parts = re.split(r'[-–—]', salary_clean)
            
            if len(parts) >= 2:
                # Parse minimum
                min_str = parts[0].strip().replace(',', '')
                min_salary = float(min_str) if min_str else None
                
                # Parse maximum
                max_str = parts[1].strip().replace(',', '')
                max_salary = float(max_str) if max_str else None
                
                return (min_salary, max_salary)
            
            return (None, None)
            
        except Exception as e:
            logger.warning(f"Error parsing salary '{salary_text}': {e}")
            return (None, None)
    
    def scrape_job_details(self, job_url: str) -> Optional[Dict]:
        """
        Scrape detailed job information from job posting page
        
        Args:
            job_url: URL of the job posting
        
        Returns:
            Detailed job dictionary
        """
        
        try:
            logger.info(f"Scraping job details from {job_url}...")
            
            response = requests.get(job_url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_details = {
                'source_url': job_url,
                'source': 'JobberMaNgh',
                'full_description': '',
                'requirements': [],
                'benefits': [],
                'application_url': job_url,
                'posted_date': None,
                'deadline': None
            }
            
            # Extract full description
            desc_elem = soup.find('div', class_=['description', 'job-description', 'job-details'])
            if desc_elem:
                job_details['full_description'] = desc_elem.get_text(strip=True)
            
            # Extract requirements
            req_elem = soup.find('div', class_=['requirements', 'requirements-list'])
            if req_elem:
                req_items = req_elem.find_all('li') or req_elem.find_all('p')
                job_details['requirements'] = [
                    item.get_text(strip=True) for item in req_items
                ][:10]  # Max 10 requirements
            
            # Extract benefits
            benefits_elem = soup.find('div', class_=['benefits', 'benefits-list'])
            if benefits_elem:
                benefit_items = benefits_elem.find_all('li') or benefits_elem.find_all('p')
                job_details['benefits'] = [
                    item.get_text(strip=True) for item in benefit_items
                ][:10]  # Max 10 benefits
            
            # Extract posted date
            date_elem = soup.find('span', class_=['posted-date', 'date-posted'])
            if date_elem:
                job_details['posted_date'] = date_elem.get_text(strip=True)
            
            # Extract deadline
            deadline_elem = soup.find('span', class_=['deadline', 'apply-by'])
            if deadline_elem:
                job_details['deadline'] = deadline_elem.get_text(strip=True)
            
            return job_details
            
        except requests.RequestException as e:
            logger.error(f"Error scraping job details: {e}")
            return None
    
    def scrape_multiple_pages(self, pages: int = 5, jobs_per_page: int = 20) -> List[Dict]:
        """
        Scrape multiple pages of jobs
        
        Args:
            pages: Number of pages to scrape
            jobs_per_page: Jobs to extract per page
        
        Returns:
            List of all scraped jobs
        """
        
        all_jobs = []
        
        for page in range(1, pages + 1):
            jobs = self.scrape(page=page, limit=jobs_per_page)
            
            if not jobs:
                logger.warning(f"No jobs found on page {page}, stopping")
                break
            
            all_jobs.extend(jobs)
            
            # Be respectful to server
            import time
            time.sleep(2)
        
        logger.info(f"Total scraped: {len(all_jobs)} jobs from {page} pages")
        return all_jobs
