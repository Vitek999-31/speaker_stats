from scrapy import Spider, Request


class PeopleSpider(Spider):
    name = "people"

    # Changed 'start' to 'start_requests'
    def start_requests(self):
        yield Request(
            url="https://statistiky.debatovani.cz/?page=lide",
            callback=self.parse,
        )

    def parse(self, response):
        # Select all rows except the header
        rows = response.xpath("//table//tr[position()>1]")
        for person in rows:
            # Use ./ to look inside the current row
            href = person.xpath("./td/a/@href").get()
            name = person.xpath("./td/a/text()").get()

            if href:
                # Extract ID (we assume its the last 4 characters)
                person_id = href.split('=')[-1]
                yield Request(
                    url=f"https://statistiky.debatovani.cz/?page=clovek.debaty&clovek_id={person_id}",
                    callback=self.parseFirst,
                    meta={'person_id': person_id, 'name': name},
                )

    def parseFirst(self, response):
        rows = response.xpath("//table//tr[position()>1]")
        if rows:
            last_row = rows[-1]
            # Use ./ to look inside the specific row
            date = last_row.xpath("./td/text()").get()

            yield {
                "name": response.meta['name'],
                "date": date,
                "person_id": response.meta['person_id'],
            }