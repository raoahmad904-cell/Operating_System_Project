
# File: warehouse_ops.py
# Member: Ahmad Rashid
# logic for threads and locking


import threading
import time
import random
from circular_buffer import CircularBuffer, BufferItem

class WarehouseController:
    def __init__(self, buffer_size):
        # using buffer logic from saad's file
        self.memory = CircularBuffer(buffer_size)
        
        #Locks and Signals
        self.main_lock = threading.Lock()
        
        # conditions for wait/notify logic
        self.not_empty = threading.Condition(self.main_lock)
        self.not_full = threading.Condition(self.main_lock)
        
        # flags
        self.is_paused = False 
        self.running = True    
        
        # default delays, will change via GUI sliders
        self.producer_delay = 1.5
        self.consumer_delay = 2.0

        self.latest_activity = "System Ready."
        self._init_log_file()

    def _init_log_file(self):
        # added utf-8 because windows was messing up emojis
        with open("system_activity.log", "w", encoding="utf-8") as f:
            f.write(f"=== WAREHOUSE LOG STARTED AT {time.ctime()} ===\n")

    def _log_action(self, message):
        # saving history to file for audit
        self.latest_activity = message
        with open("system_activity.log", "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%H:%M:%S')}] {message}\n")

    def toggle_pause_state(self):
        # handle pause button click
        self.is_paused = not self.is_paused
        state = "PAUSED ⏸️" if self.is_paused else "RESUMED ▶️"
        self._log_action(f"*** System manually {state} ***")
        return self.is_paused


    # Producer Consumer Logic

    def producer_task(self, p_id):
        # auto-acquire lock
        with self.not_full:
            
            # pause check
            while self.is_paused and self.running:
                self.not_full.wait(timeout=0.1)

            # check if buffer is full. if yes, wait here.
            while self.memory.is_full() and self.running:
                self.latest_activity = f"⚠️ Producer {p_id} WAITING (Buffer Full)"
                self.not_full.wait() 

            if not self.running: return 

            # critical section - safe to add item
            seq_num = random.randint(100, 999) 
            item = BufferItem(p_id, seq_num)
            self.memory.add_item(item) 
            
            self._log_action(f"⚙️ Producer {p_id} created [{item.display_id}]")

            # wake up consumers
            self.not_empty.notify()

    def consumer_task(self, c_id):
        with self.not_empty:
            
            # pause check
            while self.is_paused and self.running:
                self.not_empty.wait(timeout=0.1)

            # check if empty. if yes, wait.
            while self.memory.is_empty() and self.running:
                self.latest_activity = f"⏳ Consumer {c_id} WAITING (Buffer Empty)"
                self.not_empty.wait()

            if not self.running: return

            # critical section - remove item
            item = self.memory.remove_item()
            self._log_action(f"📦 Consumer {c_id} shipped [{item.display_id}]")

            # wake up producers
            self.not_full.notify()

    # Thread Loops
    
    def run_producer_thread(self, p_id):
        while self.running:
            time.sleep(self.producer_delay) 
            self.producer_task(p_id)

    def run_consumer_thread(self, c_id):
        while self.running:
            time.sleep(self.consumer_delay) 
            self.consumer_task(c_id)