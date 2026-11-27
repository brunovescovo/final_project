import pandas as pd

from final_project.host import Host
from final_project.place import Place


class City:
    """The simulation enviroment: a size x size grid of listings and their hosts."""
    
    def __init__(self, size, area_rates, rule="v0"):
        self.size = size
        self.area_rates = area_rates
        self.step = 0
        #rule= "v0": original model; rule= "v1": modified bidding rule (see Host.make_bids)
        self.rule=rule

    def initialize(self):
        """Creates one Place and one Host for every cell of the grid. """
        self.places=[]
        for place_id in range(self.size*self.size):
            #each place starts owned by the host with the same id
            self.places.append(Place(place_id,place_id,self))

        for place in self.places:
            place.setup()

        self.hosts = []
        for place in self.places:
            self.hosts.append(Host(place.host_id,place,self))

    def approve_bids(self, bids):
        """Keeps the best bids: each buyer buys at most one place, each place is sold once."""
        if len(bids) == 0:
            return []

        df = pd.DataFrame(bids)
        # most competitive bids first (stable sort: ties keep their order)
        df = df.sort_values('spread', ascending=False, kind='stable')

        buyers_used = set()
        places_used = set()
        approved = []
        for bid in df.to_dict('records'):
            if bid['buyer_id'] not in buyers_used and bid['place_id'] not in places_used:
                approved.append(bid)
                buyers_used.add(bid['buyer_id'])
                places_used.add(bid['place_id'])
        return approved

    def execute_transactions(self, transactions):
        """Moves money and ownership for every approved transaction."""
        for t in transactions:
            buyer = self.hosts[t['buyer_id']]
            seller = self.hosts[t['seller_id']]
            place = self.places[t['place_id']]

            # money: the buyer pays the bid price to the seller
            buyer.profits = buyer.profits - t['bid_price']
            seller.profits = seller.profits + t['bid_price']

            # ownership
            seller.assets.remove(place.place_id)
            buyer.assets.add(place.place_id)
            place.host_id = buyer.host_id

            # price history
            place.price[self.step] = t['bid_price']

    def clear_market(self):
        """Collects all bids, approves them and executes the approved ones."""
        bids = []
        for host in self.hosts:
            bids = bids + host.make_bids()

        transactions = self.approve_bids(bids)
        if len(transactions) > 0:
            self.execute_transactions(transactions)
        return transactions

    def iterate(self):
        """Advances the simulation by one month."""
        self.step = self.step + 1
        for place in self.places:
            place.update_occupancy()
        for host in self.hosts:
            host.update_profits()
        return self.clear_market()
            

   

