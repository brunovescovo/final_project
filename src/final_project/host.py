class Host:
    """The owner of one or more listings."""

    def __init__(self, host_id, place, city, profits=0):
        self.host_id = host_id
        self.city = city
        self.profits = profits
        self.area = place.area             # area of origin
        self.assets = {place.place_id}     # set with the ids of the places it owns

    def update_profits(self):
        """Adds this month's income of every owned listing (rate * occupancy)."""
        for place_id in self.assets:
            place = self.city.places[place_id]
            self.profits = self.profits + place.rate * place.occupancy

    def make_bids(self):
        """Returns a list of bids for the neighbouring listings the host can afford."""
        # Opportunities: neighbours of any owned place that the host does not own yet
        opportunities = set()
        for place_id in self.assets:
            for pid in self.city.places[place_id].neighbours:
                if pid not in self.assets:
                    opportunities.add(pid)

        bids = []
        for pid in sorted(opportunities):  # sorted: same order in every run
            place = self.city.places[pid]
            last_step = max(place.price)
            ask_price = place.price[last_step]  # most recent sale price

            # --- Rule that we changed (see slide 2) ---
            if self.city.rule == "v0":
                # Original rule: the buyer offers ALL its funds
                bid_price = self.profits
            else:
                # Modified rule (v1): the buyer offers the asking price plus a 5% premium
                bid_price = ask_price * 1.05

            if self.profits >= ask_price and self.profits >= bid_price:
                bid = {
                    'place_id': pid,
                    'seller_id': place.host_id,
                    'buyer_id': self.host_id,
                    'spread': self.profits - ask_price,
                    'bid_price': bid_price,
                }
                bids.append(bid)
        return bids