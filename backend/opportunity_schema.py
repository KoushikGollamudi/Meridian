class Opportunity:

    def __init__(
        self,
        title,
        organization,
        category,
        source,
        url
    ):
        self.title = title
        self.organization = organization
        self.category = category
        self.source = source
        self.url = url

    def to_dict(self):
        return {
            "title": self.title,
            "organization": self.organization,
            "category": self.category,
            "source": self.source,
            "url": self.url
        }