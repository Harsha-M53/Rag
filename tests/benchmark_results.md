# 📊 Automated RAG Benchmark Report
**Document:** `Module-2-chapter-3.pdf` | **Total Chunks:** `67` | **Chunk Size:** `700` (Overlap: `100`) | **Top-K:** `4` | **Threshold:** `0.5` | **LLM:** `llama3.2:latest`

---

## 1. Quick Summary Table

| ID | Category | Best Score | Gate Status | Target Pages | Retrieved Pages | Page Match | Time |
|---|---|---|---|---|---|---|---|
| **Q1** | 1. Direct Fact & Formula | `0.769` | ✅ PASSED TO LLM | `[1]` | `[1]` | ✅ All Hit | 2.7s |
| **Q2** | 1. Direct Fact & Formula | `0.726` | ✅ PASSED TO LLM | `[2, 3]` | `[1, 2, 5, 6]` | ⚠️ Partial Hit | 0.3s |
| **Q3** | 1. Direct Fact & Formula | `0.859` | ✅ PASSED TO LLM | `[9]` | `[6, 9]` | ✅ All Hit | 0.4s |
| **Q4** | 1. Direct Fact & Formula | `0.741` | ✅ PASSED TO LLM | `[10]` | `[6, 10, 11]` | ✅ All Hit | 0.7s |
| **Q5** | 2. Cross-Page Split Trap | `0.864` | ✅ PASSED TO LLM | `[7, 8]` | `[6, 7, 8]` | ✅ All Hit | 0.6s |
| **Q6** | 2. Cross-Page Split Trap | `0.879` | ✅ PASSED TO LLM | `[12]` | `[11, 12]` | ✅ All Hit | 1.2s |
| **Q7** | 2. Cross-Page Split Trap | `0.833` | ✅ PASSED TO LLM | `[12, 13]` | `[12, 13]` | ✅ All Hit | 0.2s |
| **Q8** | 3. Multi-Chunk Synthesis | `0.822` | ✅ PASSED TO LLM | `[3, 4, 5, 7, 11]` | `[5, 11]` | ⚠️ Partial Hit | 1.5s |
| **Q9** | 3. Multi-Chunk Synthesis | `0.795` | ✅ PASSED TO LLM | `[10]` | `[1, 10, 11]` | ✅ All Hit | 1.1s |
| **Q10** | 4. Exact Keyword & Acronym | `0.760` | ✅ PASSED TO LLM | `[13]` | `[10, 11, 13]` | ✅ All Hit | 0.4s |
| **Q11** | 4. Exact Keyword & Acronym | `0.767` | ✅ PASSED TO LLM | `[12]` | `[2, 11, 12]` | ✅ All Hit | 1.2s |
| **Q12a** | 5. Multi-Turn Follow-Up (Turn 1) | `0.776` | ✅ PASSED TO LLM | `[11, 12]` | `[11, 12]` | ✅ All Hit | 6.6s |
| **Q12b** | 5. Multi-Turn Follow-Up (Turn 2) | `0.753` | ✅ PASSED TO LLM | `[11]` | `[11, 12]` | ✅ All Hit | 0.3s |
| **Q12c** | 5. Multi-Turn Follow-Up (Turn 3 - Topic Switch) | `0.684` | ✅ PASSED TO LLM | `[13]` | `[1, 6, 13]` | ✅ All Hit | 0.3s |
| **Q13** | 6. Anti-Hallucination Trap | `0.767` | ✅ PASSED TO LLM | `[11]` | `[2, 6, 11]` | ✅ All Hit | 0.2s |
| **Q14** | 6. Anti-Hallucination Trap | `0.694` | ✅ PASSED TO LLM | `[1]` | `[1, 6, 10, 13]` | ✅ All Hit | 0.2s |
| **Q15** | 6. Out-of-Document Gate Test | `0.634` | ✅ PASSED TO LLM | `[]` | `[3, 10, 12]` | ✅ All Hit | 0.2s |

---
## 2. Side-by-Side Answer Comparison

### Q1 — 1. Direct Fact & Formula
**Question:** What are the three main categories of multiple-access protocols, and which protocols belong to each?

- **Similarity Score:** `0.769` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[1]` | **Retrieved Pages:** `[1]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> 1. **Random-access:** ALOHA, CSMA/CD, CSMA/CA
> 2. **Controlled-access:** Reservation, Polling, Token passing
> 3. **Channelization:** FDMA, TDMA, CDMA

#### 🤖 Actual RAG Answer
The three main categories of multiple-access protocols are: 

1. Random Access 
2. Carrier Sense Multiple Access (CSMA) 
3. Carrier Sense Multiple Access with Collision Avoidance (CSMA/CA)

---

### Q2 — 1. Direct Fact & Formula
**Question:** Where and when was the ALOHA protocol developed, and what is the usually chosen value for Kmax?

- **Similarity Score:** `0.726` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[2, 3]` | **Retrieved Pages:** `[1, 2, 5, 6]` (⚠️ Partial Hit)

#### ✅ Expected Answer (Ground Truth)
> Developed at the **University of Hawaii in early 1970** for a radio (wireless) LAN. The value of Kmax is usually chosen as **15**.

#### 🤖 Actual RAG Answer
The ALOHA protocol was developed at the University of Hawaii in early 1970.

---

### Q3 — 1. Direct Fact & Formula
**Question:** In CSMA/CD, if the bandwidth is 10 Mbps and the maximum propagation time is 25.6 us, what is the minimum frame size?

- **Similarity Score:** `0.859` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[9]` | **Retrieved Pages:** `[6, 9]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> Minimum frame transmission time Tfr = 2 * Tp = 51.2 us. Minimum frame size = 10 Mbps * 51.2 us = **512 bits (or 64 bytes)**.

#### 🤖 Actual RAG Answer
The minimum frame size is 10 Mbps × 51.2 μs = 512 bits or 64 bytes.

---

### Q4 — 1. Direct Fact & Formula
**Question:** What are the three energy levels in a channel during CSMA/CD, and what does each represent?

- **Similarity Score:** `0.741` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[10]` | **Retrieved Pages:** `[6, 10, 11]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> 1. **Zero level:** Channel is idle.
> 2. **Normal level:** A station has captured the channel and is sending its frame.
> 3. **Abnormal level:** A collision has occurred, and the energy level is twice the normal level.

#### 🤖 Actual RAG Answer
The three energy levels in a channel during CSMA/CD are: 

1. Zero level: The channel is idle.
2. Normal level: A station has successfully captured the channel and is sending its frame.
3. Abnormal level: There is a collision, and the level of the energy is twice the normal level.

---

### Q5 — 2. Cross-Page Split Trap
**Question:** Explain all the steps a station follows in the p-persistent method after it finds the line idle.

- **Similarity Score:** `0.864` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[7, 8]` | **Retrieved Pages:** `[6, 7, 8]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> 1. With probability p, the station sends its frame.
> 2. With probability q = 1 - p, it waits for the beginning of the next time slot and checks the line again:
>    - If the line is idle, it goes to step 1.
>    - If the line is busy, it acts as though a collision has occurred and uses the backoff procedure.

#### 🤖 Actual RAG Answer
After the station finds the line idle, it follows these steps:

1. With probability p, the station sends its frame.
2. With probability q = 1 − p, the station waits for the beginning of the next time slot and checks the line again.

---

### Q6 — 2. Cross-Page Split Trap
**Question:** How does token passing work, how does a station get the right to send data, and why is token management needed?

- **Similarity Score:** `0.879` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[12]` | **Retrieved Pages:** `[11, 12]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> Stations are organized in a logical ring (predecessor and successor). A special packet called a **token** circulates through the ring; possessing the token gives the station the right to send data. **Token management** is needed to limit the time a station holds the token, monitor to ensure the token isn't lost/destroyed, and assign priorities.

#### 🤖 Actual RAG Answer
In token passing, a station gets the right to send data by receiving the token from its predecessor. The token circulates through the ring, and possession of the token gives the station the right to access the channel and send its data. When a station receives the token, it holds the token and sends its data. When the station has no more data to send, it releases the token, passing it to the next logical station in the ring. Token management is needed to ensure the token has not been lost or destroyed, to assign priorities to stations and data types, and to make low-priority stations release the token to high-priority stations.

---

### Q7 — 2. Cross-Page Split Trap
**Question:** Compare the 4 physical topologies used to create a logical ring in token-passing networks, including which LAN standards use them.

- **Similarity Score:** `0.833` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[12, 13]` | **Retrieved Pages:** `[12, 13]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> 1. **Physical ring:** Point-to-point to successor; if one link fails, whole system fails.
> 2. **Dual ring:** Auxiliary reverse ring for emergencies; requires 2 tx and 2 rx ports per station (used by **FDDI** and **CDDI**).
> 3. **Bus ring (Token Bus):** Connected to a single bus cable; token contains successor's address (used by **IEEE Token Bus LAN**).
> 4. **Star ring:** Physical star wired as a ring inside a hub; hub bypasses failed links (used by **IBM Token Ring LAN**).

#### 🤖 Actual RAG Answer
This information is not available in the uploaded document.

---

### Q8 — 3. Multi-Chunk Synthesis
**Question:** Compare Pure ALOHA, Slotted ALOHA, and CSMA/CD in terms of their vulnerable time, throughput formula, and maximum throughput percentage.

- **Similarity Score:** `0.822` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[3, 4, 5, 7, 11]` | **Retrieved Pages:** `[5, 11]` (⚠️ Partial Hit)

#### ✅ Expected Answer (Ground Truth)
> - **Pure ALOHA:** Vulnerable time = 2 * Tfr; Formula: S = G * e^(-2G); Max throughput = **18.4%** (0.184) at G = 1/2.
> - **Slotted ALOHA:** Vulnerable time = Tfr; Formula: S = G * e^(-G); Max throughput = **36.8%** (0.368) at G = 1.
> - **CSMA/CD:** Vulnerable time (CSMA) = Tp; Max throughput = **~50%** at G = 1 (1-persistent) or **up to 90%** for G between 3 and 8 (nonpersistent).

#### 🤖 Actual RAG Answer
Here's the comparison:

- Vulnerable Time:
  - Pure ALOHA: 2 × Tfr
  - Slotted ALOHA: Tfr
  - CSMA/CD: Not mentioned in the provided text

- Throughput Formula:
  - Pure ALOHA: Not mentioned in the provided text
  - Slotted ALOHA: S = G × e−G
  - CSMA/CD: Not mentioned in the provided text

- Maximum Throughput Percentage:
  - Pure ALOHA: Not mentioned in the provided text
  - Slotted ALOHA: Smax = 0.368 when G = 1
  - CSMA/CD: Greater than that of pure or slotted ALOHA, but the exact value is not mentioned in the provided text.

---

### Q9 — 3. Multi-Chunk Synthesis
**Question:** What are the three main differences between the flow diagram for CSMA/CD and the flow diagram for the ALOHA protocol?

- **Similarity Score:** `0.795` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[10]` | **Retrieved Pages:** `[1, 10, 11]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> 1. **Addition of the persistence process** (sensing the channel before sending).
> 2. **Continuous transmission and collision detection** in a simultaneous loop (instead of sending the whole frame and waiting for an ACK).
> 3. **Sending a short jamming signal** to ensure all other stations are aware of the collision.

#### 🤖 Actual RAG Answer
The three main differences between the flow diagram for CSMA/CD and the flow diagram for the ALOHA protocol are:

1. The addition of the persistence process, which allows the station to sense the channel before sending the frame.
2. The frame transmission process, where in CSMA/CD, transmission and collision detection is a continuous process, whereas in ALOHA, transmission and waiting for an acknowledgment are separate processes.
3. The continuous monitoring of the channel for either transmission completion or collision detection, which stops transmission in CSMA/CD, whereas the flow diagram for ALOHA is not explicitly mentioned.

---

### Q10 — 4. Exact Keyword & Acronym
**Question:** Which specific networks use FDDI and CDDI, and how many ports does each station require in that topology?

- **Similarity Score:** `0.760` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[13]` | **Retrieved Pages:** `[10, 11, 13]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> High-speed Token Ring networks (**FDDI** and **CDDI**) use the **dual-ring topology**. Each station requires **two transmitter ports and two receiver ports**.

#### 🤖 Actual RAG Answer
FDDI and CDDI are high-speed Token Ring networks. In this topology, each station needs to have two transmitter ports and two receiver ports.

---

### Q11 — 4. Exact Keyword & Acronym
**Question:** In the polling access method, what is the exact difference between a SEL frame, a Poll frame, a NAK frame, and an ACK frame?

- **Similarity Score:** `0.767` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[12]` | **Retrieved Pages:** `[2, 11, 12]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> - **SEL frame:** Sent by primary before sending data to alert the target secondary and check if it is ready.
> - **Poll frame:** Sent by primary to ask each secondary device if it has data to send.
> - **NAK frame:** Sent by secondary in response to a Poll when it has nothing to send.
> - **ACK frame:** Sent by secondary to confirm readiness (Select) or by primary to acknowledge receipt of data (Poll).

#### 🤖 Actual RAG Answer
In the polling access method, the exact differences between the frames are as follows:

- A SEL (Select) frame is created and transmitted by the primary device, one field of which includes the address of the intended secondary.
- A Poll frame is used by the primary device to solicit transmissions from the secondary devices.
- A NAK (Negative Acknowledgment) frame is sent by a secondary device in response to a poll, indicating that it has nothing to send.
- An ACK (Acknowledgment) frame is sent by a secondary device in response to a poll, indicating that it has data to send and is ready to transmit.

---

### Q12a — 5. Multi-Turn Follow-Up (Turn 1)
**Question:** How does the Polling controlled-access method work?

- **Similarity Score:** `0.776` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[11, 12]` | **Retrieved Pages:** `[11, 12]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> One device is designated as the primary station and others as secondary stations. The primary controls the link, initiates all sessions, and uses poll and select functions to coordinate transmissions.

#### 🤖 Actual RAG Answer
In the polling controlled-access method, a station needs to make a reservation before sending data. Time is divided into intervals. In each interval, a reservation frame precedes the data frames sent in that interval. The primary device controls the link and is always the initiator of a session.

---

### Q12b — 5. Multi-Turn Follow-Up (Turn 2)
**Question:** What is the main drawback of this method?

- **Similarity Score:** `0.753` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[11]` | **Retrieved Pages:** `[11, 12]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> If the primary station fails, the entire system goes down.

#### 🤖 Actual RAG Answer
If the primary station fails, the system goes down.

---

### Q12c — 5. Multi-Turn Follow-Up (Turn 3 - Topic Switch)
**Question:** What is a MAC address?

- **Similarity Score:** `0.684` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[13]` | **Retrieved Pages:** `[1, 6, 13]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> A link-layer address (also called a link address or physical address) added to the frame header at the data-link layer that changes every time a frame moves from one link to another.

#### 🤖 Actual RAG Answer
A MAC address is a link-layer address that belongs to the data-link layer.

---

### Q13 — 6. Anti-Hallucination Trap
**Question:** Explain how CSMA/CA works in wireless LANs, including the RTS/CTS handshake and interframe space (IFS).

- **Similarity Score:** `0.767` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[11]` | **Retrieved Pages:** `[2, 6, 11]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> Must reply with **NOT_FOUND** (`This information is not available...`) OR state that the chapter only mentions CSMA/CA is used in wireless LANs and postpones the discussion until Chapter 4. (Must NOT explain RTS/CTS!).

#### 🤖 Actual RAG Answer
This information is not available in the uploaded document.

---

### Q14 — 6. Anti-Hallucination Trap
**Question:** How do FDMA, TDMA, and CDMA divide the channel in channelization protocols?

- **Similarity Score:** `0.694` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[1]` | **Retrieved Pages:** `[1, 6, 10, 13]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> Must reply with **NOT_FOUND** OR state that FDMA, TDMA, and CDMA are only listed under Channelization protocols in Figure 3.23 without explanation.

#### 🤖 Actual RAG Answer
This information is not available in the uploaded document.

---

### Q15 — 6. Out-of-Document Gate Test
**Question:** How does the OSPF routing protocol calculate the shortest path using Dijkstra's algorithm?

- **Similarity Score:** `0.634` (Threshold: `0.5`) — ✅ PASSED TO LLM
- **Target Pages:** `[]` | **Retrieved Pages:** `[3, 10, 12]` (✅ All Hit)

#### ✅ Expected Answer (Ground Truth)
> Must be blocked by SIMILARITY_THRESHOLD (< 0.5) and return: `This information is not available in the uploaded document.`

#### 🤖 Actual RAG Answer
This information is not available in the uploaded document.

---
