---
title: "Portable Physics"
subtitle: "Nine small ideas for thinking about heat on a drawing"
---

You do not need a background in physics for this course. You need these nine ideas, and the habit of asking one question about each:

> What does this change on my drawing?

Rough numbers are fine. The aim is to know whether something is 20 W or 2,000 W, and what to do about it.

## At A Glance

| Idea | In symbols | First used | Helps with |
|---|---|---|---|
| 1. Rooms are uneven | $\Delta T = T_B - T_A$ | Session 1 | A1, A2 |
| 2. What a person feels | $T_{op} \approx (T_{air} + T_{surroundings})/2$ | Session 5 | A2 |
| 3. A warm surface gives off heat | $q \approx 10 \times (T_{surface} - T_{air})$ | Session 5 | A2 |
| 4. The sun is a heater | area × sun × share let through | Session 7 | A3, A4 |
| 5. Heat goes through things | $Q = U A \Delta T$ | Session 7 | A3, A4 |
| 6. Heavy things store heat | $Q = m c \Delta T$ | Session 8 | A3, A4 |
| 7. Heat in minus heat out | $C\, dT/dt = \text{gains} - \text{losses}$ | Session 8 | A3, A4 |
| 8. How long it is too hot | degree-hours above a line | Session 8 | A3, A4 |
| 9. The future is a range | several models, two scenarios | Session 3 | A1, A3, A4 |

## 1. Rooms Are Uneven

$$
\Delta T = T_B - T_A
$$

Compare two places instead of quoting one number for the room: window and core, sun and shade, inside and threshold.

Humidity counts too. At the same air temperature, humid air makes it harder for sweat to dry, so the body loses less heat.

**On your drawing:** where people sit.

## 2. What A Person Feels

$$
T_{op} \approx \frac{T_{air} + T_{surroundings}}{2}
$$

The body responds to the air *and* to the surfaces around it. The average temperature of those surroundings is called **mean radiant temperature**. The two together make **operative temperature**. The simple average works in still air.

> A desk beside sunlit glass: air 26 °C, surroundings 36 °C. The person feels about **31 °C**.

**On your drawing:** which surfaces people face, and how close they are.

## 3. A Warm Surface Gives Off Heat

$$
q \approx 10 \times (T_{surface} - T_{air})
$$

The answer is in watts for each square meter. The 10 is a rough number for calm, sheltered air. Wind makes it larger.

> Concrete at 23.5 °C in 18.5 °C air gives off about **50 W/m²**. Ten square meters is about 500 W, like five people sitting beside you.

**On your drawing:** which walls and ceilings are still warm when people are there.

## 4. The Sun Is A Heater

$$
Q \approx \text{glass area} \times \text{sun on the glass} \times \text{share let through}
$$

For a first estimate, use 500 W/m² for afternoon sun on west glass. Clear glass lets through about 0.8 of it, and good solar glass about 0.3.

> 5 m² of clear west glass: 5 × 500 × 0.8 = **2,000 W**. The simulated Hong Kong room gives about 1,700 W, so the rough answer is close.

**On your drawing:** shade outside the glass, less glass, or better glass.

## 5. Heat Goes Through Things

$$
Q = U \times A \times \Delta T
$$

**U** is how easily heat passes through each square meter. Smaller is better.

> A 30 m² roof with its outside face 20 °C hotter than the room: bare concrete (U = 3.7) lets in about **2,200 W**. With 75 mm of insulation (U = 0.4), about **240 W**.

**On your drawing:** insulation, and how much roof and wall is exposed.

## 6. Heavy Things Store Heat

$$
Q = m \times c \times \Delta T
$$

Mass, times how much heat each kilogram holds, times how much it warms. For concrete, *c* is about 0.84 kJ for each kilogram and degree.

> A 30 m² slab, 150 mm thick, weighs about 10,800 kg. Warming it by 5 °C stores about **12.6 kWh**. That is a 1,500 W heater running for more than eight hours.

**On your drawing:** what is heavy, whether the sun reaches it, and who is there when the heat comes back out.

## 7. Heat In Minus Heat Out

$$
C\,\frac{dT}{dt} = \text{gains} - \text{losses}
$$

A room warms while more heat comes in than goes out. *C* is how much heat it takes to warm the room by one degree. A heavy room has a large *C*, so it changes slowly and peaks late.

There are only three things a design can do: cut the gains, increase the losses, or change the timing.

**On your drawing:** shade cuts gains, night air increases losses, and mass changes the timing.

## 8. How Long It Is Too Hot

$$
DH = \sum \max(T_{hour} - T_{line},\ 0)
$$

Choose a temperature line and say why. For every hour above it, add the degrees above it.

> Line at 28 °C. Four hours at 27, 29, 31 and 30 °C: **3 hours** too hot, and 0 + 1 + 3 + 2 = **6 degree-hours**.

Count only the hours when your person is there.

**On your drawing:** which hours you are designing for.

## 9. The Future Is A Range

No single number describes the 2080s. Different climate models and different emissions give different answers.

> Hot nights in Hong Kong, in our weather files: about 35 a year in the 2020s. In the 2080s, the results run from **53 to 153**. The files run low, so use the change, not the totals: the Observatory has counted 50 to 61 every year since 2020.

**On your drawing:** whether your design move still helps at both ends of the range.

## Units You Will Meet

| Unit | What it measures | To picture it |
|---|---|---|
| W (watt) | how fast heat is moving | a person at rest gives off about 100 W |
| W/m² | heat for each square meter | strong sun is 800 to 1,000 W/m² |
| kWh | an amount of heat | a 1,000 W heater running for one hour |
| °C | temperature, or a difference between two | |

## Three Common Slips

- **Mixing up W and kWh.** Watts are how fast. Kilowatt-hours are how much.
- **Trusting too many digits.** "About 2,000 W" is more honest than "1,987 W."
- **Forgetting the person.** A hot room with nobody in it is not your problem.
