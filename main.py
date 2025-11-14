import os.path
import luigi
import pandas as pd
from tqdm import tqdm
import requests
from bs4 import BeautifulSoup


def current_time():
    import datetime
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")



class ScrapeData(luigi.Task):
    """
    Scrapes quotes data and saves it to a CSV file.
    """

    def requires(self):
        pass

    def run(self):
        full_data = []
        for page in tqdm(range(1, 11)):
            resp = requests.get(f"https://quotes.toscrape.com/page/{page}")
            soup = BeautifulSoup(resp.text, "html.parser")
            raw_data = soup.find_all("div", class_="quote")

            for data in raw_data:
                quotes = data.find("span").text
                author = data.find("small").text
                tags = data.find_all("a", class_="tag")
                get_tag = [tag.text for tag in tags]

                data_dict = {
                    "quote": quotes,
                    "author": author,
                    "tags": get_tag,
                    "scrapped_at": current_time()
                }
                full_data.append(data_dict)

        output_path = self.output().path
        output_dir = os.path.dirname(output_path)

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        quote_data = pd.DataFrame(full_data)
        quote_data.to_csv(output_path, index=False)

    def output(self):
        return luigi.LocalTarget("data/raw/quotes_raw_data.csv")


class TransformDatabaseData(luigi.Task):
    """
    Transforms the database data.
    """

    def requires(self):
        return ScrapeData()

    def run(self):
        extracted_data = pd.read_csv(self.input().path)



        extracted_data["tag"] = extracted_data["tags"]

        output_dir = os.path.dirname(self.output().path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        extracted_data.to_csv(self.output().path, index=False)

    def output(self):
        return luigi.LocalTarget("data/transform/final_db_transform_data.csv")


if __name__ == "__main__":

    luigi.build([ScrapeData(), TransformDatabaseData()], local_scheduler=True)