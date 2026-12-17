import math

def heart_rate(rr_boxes):
    return 1500 / rr_boxes          # small boxes between two R waves

def qt_ms(qt_boxes):
    return qt_boxes * 40            # each small box = 40 ms

def rr_seconds(rr_boxes):
    return rr_boxes * 0.04

def fridericia(qt, rr):
    return qt / (rr ** (1/3))

def bazett(qt, rr):
    return qt / math.sqrt(rr)

def framingham(qt, rr):
    return qt + 154 * (1 - rr)

def hodges(qt, hr):
    return qt + 1.75 * (hr - 60)

rr_boxes = float(input("Small boxes between R-R: "))
qt_boxes = float(input("Small boxes from Q to end of T: "))

hr = heart_rate(rr_boxes)
qt = qt_ms(qt_boxes)
rr = rr_seconds(rr_boxes)

print(f"Heart rate: {hr:.0f} bpm")
print(f"QT: {qt:.0f} ms")
print(f"QTcF (Fridericia): {fridericia(qt, rr):.0f} ms")
print(f"QTcB (Bazett): {bazett(qt, rr):.0f} ms")
print(f"QTc Framingham: {framingham(qt, rr):.0f} ms")
print(f"QTc Hodges: {hodges(qt, hr):.0f} ms")