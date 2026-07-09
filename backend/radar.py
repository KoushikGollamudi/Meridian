from source_registry import get_all_sources


class OpportunityRadar:

    def __init__(self):
        self.sources = get_all_sources()

    def scan(self):

        print("SCANNING SOURCES...\n")

        for source in self.sources:
            print(f"Checking {source}")

        print("\nScan Complete.")