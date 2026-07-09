import requests
from bs4 import BeautifulSoup


def fetch_title(url):

    response = requests.get(url)

    soup = BeautifulSoup(response.text, "html.parser")

    title = soup.title.text

    return title