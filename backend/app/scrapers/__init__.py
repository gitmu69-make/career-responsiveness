"""
Web scrapers for job data collection
"""

from app.scrapers.generic_job_scraper import (
    GenericJobScraper,
    LinkedInJobScraper,
    HubtelJobScraper,
    JumiaJobScraper,
)

__all__ = [
    'GenericJobScraper',
    'LinkedInJobScraper',
    'HubtelJobScraper',
    'JumiaJobScraper',
]
