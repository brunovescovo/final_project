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

   

