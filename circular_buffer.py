
# File: circular_buffer.py
# Member Name: Saad Zia
# Role: Buffer Logic & Memory Management
# Description: This file implements the Circular Buffer manually 
# without using Python's built-in Queue library.

import datetime

# I am using a Dictionary here to map Producer IDs to specific colors.
# This helps in the GUI to visually identify which thread created which item.
PRODUCER_COLORS = {
    1: "#3498db", # Blue   (Producer 1)
    2: "#e74c3c", # Red    (Producer 2)
    3: "#9b59b6", # Purple (Producer 3)
    4: "#f1c40f"  # Yellow (Producer 4)
}

class BufferItem:
    """ 
    This class acts as a container for our data. 
    Instead of just storing a simple string, I am storing an object 
    so I can track metadata like who made the item and at what time.
    """
    def __init__(self, producer_id, item_seq):
        self.producer_id = producer_id
        
        # Creating a display ID (e.g., "P1-1045") for the GUI label
        self.display_id = f"P{producer_id}-{item_seq}"
        
        # capturing the exact time of creation for logging purposes
        self.timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        
        # Assigning the color based on the Producer ID defined above
        # If ID is not found, it defaults to Grey.
        self.color = PRODUCER_COLORS.get(producer_id, "#95a5a6")

class CircularBuffer:
    """ 
    My manual implementation of a Ring Buffer (Circular Queue).
    I am using a fixed-size list and managing indices manually 
    to simulate how low-level OS memory works.
    """
    def __init__(self, size):
        self.size = size
        
        # Initializing the memory block with 'None' to represent empty slots.
        # This simulates a fixed array in C/C++.
        self.buffer = [None] * size
        
        # Pointers to track positions:
        # in_index  -> Where the Producer will WRITE data next.
        # out_index -> Where the Consumer will READ data next.
        self.in_index = 0
        self.out_index = 0
        
        # 'count' keeps track of total items currently in the buffer.
        # This helps avoiding complex pointer math for full/empty checks.
        self.count = 0

    #Helper Functions for Synchronization
    
    def is_full(self):
        # The Producer will call this. If True, the Producer must Wait.
        return self.count == self.size

    def is_empty(self):
        # The Consumer will call this. If True, the Consumer must Wait.
        return self.count == 0

    # --- CORE LOGIC: Adding Data (Producer) ---
    def add_item(self, item_obj):
        """ 
        Writes an item to the buffer at the current write-head position.
        """
        # 1. Place the item in the memory slot
        self.buffer[self.in_index] = item_obj
        
        # 2. Update the Write Pointer
        # CRITICAL LOGIC: I use Modulo (%) operator here.
        # Logic: (Current Index + 1) % Size
        # Example: If size is 8 and index is 7: (7+1) % 8 = 0.
        # This wraps the pointer back to the start, creating the circle.
        self.in_index = (self.in_index + 1) % self.size
        
        # 3. Increment the total item count
        self.count += 1

    # --- CORE LOGIC: Removing Data (Consumer) ---
    def remove_item(self):
        """ 
        Reads and removes an item from the buffer at the current read-head position.
        """
        # 1. Retrieve the item to return it later
        item_obj = self.buffer[self.out_index]
        
        # 2. Logically clear the slot (for visualization purposes)
        self.buffer[self.out_index] = None 
        
        # 3. Update the Read Pointer using the same Modulo logic
        # Moves the pointer forward, wrapping around if it hits the end.
        self.out_index = (self.out_index + 1) % self.size
        
        # 4. Decrement the count since an item was removed
        self.count -= 1
        
        return item_obj

    def get_snapshot(self):
        """ 
        This function is used by the GUI thread (main.py).
        Since the GUI needs to know the state of the buffer to draw it,
        I pack all necessary data into a dictionary and return it.
        """
        return {
            "buffer_data": self.buffer,
            "in_ptr": self.in_index,
            "out_ptr": self.out_index,
            "capacity": self.size,    # Used by GUI to draw the correct number of slots
            "fill_level": self.count
        }