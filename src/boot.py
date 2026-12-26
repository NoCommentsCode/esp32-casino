# src/boot.py
import gc, machine
machine.freq(160_000_000)
gc.collect()
print("boot: free heap", gc.mem_free())