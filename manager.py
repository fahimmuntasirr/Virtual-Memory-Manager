from collections import deque, OrderedDict

class VirtualMemoryManager:
    def __init__(self, num_frames=3, tlb_size=2, replacement_strategy="FIFO"):
        self.num_frames = num_frames
        self.tlb_size = tlb_size
        self.replacement_strategy = replacement_strategy

        self.page_table = {}
        self.tlb = OrderedDict()
        self.frame_list = []
        self.frame_queue = deque()

        self.total_accesses = 0
        self.page_faults = 0
        self.tlb_hits = 0
        self.log = []

    def access_memory(self, page_number):
        self.total_accesses += 1

        if page_number in self.tlb:
            self.tlb_hits += 1
            frame_number = self.tlb[page_number]
            self.log.append(f"TLB HIT: Page {page_number} -> Frame {frame_number}")
            if self.replacement_strategy == "LRU":
                self.tlb.move_to_end(page_number)
            return

        if page_number in self.page_table:
            frame_number = self.page_table[page_number]
            self.log.append(f"PAGE TABLE HIT: Page {page_number} -> Frame {frame_number}")
            self.update_tlb(page_number, frame_number)
            if self.replacement_strategy == "LRU":
                if page_number in self.frame_list:
                    self.frame_list.remove(page_number)
                    self.frame_list.append(page_number)
            return

        self.page_faults += 1
        frame_number = self.handle_page_fault(page_number)
        self.update_tlb(page_number, frame_number)

    def handle_page_fault(self, page_number):
        if len(self.frame_list) < self.num_frames:
            frame_number = len(self.frame_list)
        else:
            if self.replacement_strategy == "FIFO":
                victim_page = self.frame_queue.popleft()
            elif self.replacement_strategy == "LRU":
                victim_page = self.frame_list.pop(0)
            else:
                raise ValueError("Invalid replacement strategy")

            frame_number = self.page_table[victim_page]
            self.log.append(f"REPLACED: Page {victim_page} removed from Frame {frame_number}")

            del self.page_table[victim_page]
            if victim_page in self.tlb:
                del self.tlb[victim_page]

        self.page_table[page_number] = frame_number
        self.frame_list.append(page_number)
        if self.replacement_strategy == "FIFO":
            self.frame_queue.append(page_number)

        self.log.append(f"PAGE FAULT: Loaded Page {page_number} -> Frame {frame_number}")
        return frame_number

    def update_tlb(self, page_number, frame_number):
        if page_number in self.tlb:
            del self.tlb[page_number]
        elif len(self.tlb) >= self.tlb_size:
            self.tlb.popitem(last=False)
        self.tlb[page_number] = frame_number

    def report(self):
        return {
            "total_accesses": self.total_accesses,
            "page_faults": self.page_faults,
            "tlb_hits": self.tlb_hits,
            "tlb_hit_rate": f"{self.tlb_hits / self.total_accesses * 100:.2f}%",
            "page_fault_rate": f"{self.page_faults / self.total_accesses * 100:.2f}%",
            "log": self.log
        }
