"""
烟草招聘信息采集工具
Tobacco Recruitment Information Scraper
"""

import json
import logging
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from config import OUTPUT_FILE, REQUEST_HEADERS, REQUEST_TIMEOUT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


@dataclass
class JobPosting:
    """Represents a single tobacco recruitment job posting."""

    title: str
    company: str
    location: str = ""
    deadline: str = ""
    url: str = ""
    source: str = ""
    collected_at: str = ""


class TobaccoJobScraper:
    """Scrapes tobacco recruitment information from public job listing pages."""

    # 烟草行业公开招聘页面（国家烟草专卖局等）
    SOURCES = [
        {
            "name": "国家烟草专卖局",
            "url": "https://www.tobacco.gov.cn/html/ywpd/rczp/index.html",
        },
    ]

    def __init__(self, output_file: str = OUTPUT_FILE):
        self.output_file = output_file
        self.session = requests.Session()
        self.session.headers.update(REQUEST_HEADERS)

    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch a web page and return a BeautifulSoup object."""
        try:
            response = self.session.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            return BeautifulSoup(response.text, "lxml")
        except requests.RequestException as exc:
            logger.warning("Failed to fetch %s: %s", url, exc)
            return None

    def parse_tobacco_gov(self, soup: BeautifulSoup, base_url: str) -> List[JobPosting]:
        """Parse job listings from the tobacco government website."""
        jobs: List[JobPosting] = []
        # Look for list items / links that represent job postings
        for item in soup.select("ul.list li, .news-list li, .zp-list li"):
            link = item.find("a")
            if not link:
                continue
            title = link.get_text(strip=True)
            href = link.get("href", "")
            job_url = urljoin(base_url, href) if href else base_url
            date_tag = item.find(class_=lambda c: c and "date" in c.lower())
            deadline = date_tag.get_text(strip=True) if date_tag else ""
            # Try to extract location from a dedicated span/tag if present
            loc_tag = item.find(class_=lambda c: c and ("loc" in c.lower() or "area" in c.lower()))
            location = loc_tag.get_text(strip=True) if loc_tag else ""
            jobs.append(
                JobPosting(
                    title=title,
                    company="国家烟草专卖局",
                    location=location,
                    url=job_url,
                    deadline=deadline,
                    source="tobacco.gov.cn",
                    collected_at=datetime.now().isoformat(),
                )
            )
        return jobs

    def scrape_source(self, source: dict) -> List[JobPosting]:
        """Scrape job postings from a single source."""
        name = source["name"]
        url = source["url"]
        logger.info("Scraping %s (%s) …", name, url)
        soup = self.fetch_page(url)
        if soup is None:
            return []
        return self.parse_tobacco_gov(soup, url)

    def run(self) -> List[JobPosting]:
        """Run the scraper for all configured sources and save results."""
        all_jobs: List[JobPosting] = []
        for source in self.SOURCES:
            jobs = self.scrape_source(source)
            logger.info("Found %d postings from %s", len(jobs), source["name"])
            all_jobs.extend(jobs)
            time.sleep(1)  # be polite to servers

        self._save(all_jobs)
        return all_jobs

    def _save(self, jobs: List[JobPosting]) -> None:
        """Save collected job postings to a JSON file."""
        data = [asdict(job) for job in jobs]
        with open(self.output_file, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        logger.info("Saved %d postings to %s", len(jobs), self.output_file)


if __name__ == "__main__":
    scraper = TobaccoJobScraper()
    results = scraper.run()
    print(f"\n共采集到 {len(results)} 条烟草招聘信息，已保存至 {OUTPUT_FILE}")
