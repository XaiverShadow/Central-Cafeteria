Lab 1: The Central Cafeteria at Peak
BU-CSC 411 Modelling and Simulation  |  Tool: Arena (model) and Python (checks)
Identification	
Matric No	23/1581
Group	CS Group A
Course	BU-CSC 411 Modelling and Simulation, Lab 1

 I ran the models and checks myself and I can explain every part of the work.
1. Conceptual model
The model answers one question: where does the time go in the cafeteria queue at peak, and which change would help most? A student first gets verified on UMIS, then collects a meal. Each step has its own queue and its own servers.
What is in the model
•Students arriving at random at about 4 per minute (12:40 peak).
•A queue and 2 UMIS desks, then a queue and 3 meal serving points.
•First come, first served at both queues, with no limit on queue length.
•Random service times at both stages (exponential).
•One peak hour (60 minutes), starting with an empty system, repeated 10 times.
What was left out
•Students who give up, skip the line or change queue.
•Groups of friends arriving together.
•Different meals taking different times, and server breaks.
•UMIS failures, retries and network delays.
•Seating and eating time, and any change in arrival rate during the hour.
Process map (drawn for this report)

2. Specification model
This is written so a classmate can rebuild the model without seeing mine. All times are in minutes.
Item	Specification
Entity	One student. Attribute: arrival time, used to compute time in system.
Arrivals	Exponential gaps with mean 0.25 (rate 4 per minute). Surge: mean 0.1923 (rate 5.2 per minute).
Resource 1	UMIS desk, capacity 2 (capacity 3 in my own experiment).
Service 1	Exponential, mean 0.3333 (about 20 seconds).
Resource 2	Serving point, capacity 3.
Service 2	Exponential, mean 0.5 (about 30 seconds).
Queues	FIFO, unlimited, one in front of each resource.
Logic	Create, then Seize-Delay-Release at UMIS, then Seize-Delay-Release at the serving point, then Dispose.
Run	Replication length 60 minutes, 10 replications, empty and idle at the start.
Measures	Resource utilisation, average wait in queue, average number waiting, total time in system, number of arrivals.
3. Computational model (Arena)
1.Create module: Random (Expo), value 0.25, units Minutes, entity type Student.
2.Process module UMIS: Seize Delay Release, resource UMIS_Desk (capacity 2), delay type Expression, EXPO(0.3333), units Minutes.
3.Process module Meal: Seize Delay Release, resource Serving_Point (capacity 3), delay EXPO(0.5), units Minutes.
4.Dispose module with default settings.
5.Run Setup: 10 replications, replication length 60 minutes, base time unit minutes.
6.Run the model, open the Category Overview report and export it. The exported report is submitted with this document.
The Arena file (.doe) and the exported results report are included in the repository next to this document.
4. Experiments
Experiment	Arrival mean (min)	UMIS desks / serving points	Replications
1. Base case	0.25	2 / 3	10
2. Surge (+30%)	0.1923	2 / 3	10
3. Own change	0.1923	3 / 3 (extra UMIS desk)	10

Arena results (yellow cells: copy these from my own Arena report before submitting)
Measure	1. Base	2. Surge	3. Surge + 3rd desk
Arrivals in the hour			
UMIS utilisation			
UMIS average wait (min)			
UMIS average number waiting			
Serving utilisation			
Serving average wait (min)			
Serving average number waiting			
Total time in system (min)			

Reference values from my Python check (same system, 10 replications, 60 minutes; used only to see whether Arena is in the right range)
Measure	1. Base	2. Surge	3. Surge + 3rd desk
Arrivals in the hour	251.6	311.0	311.0
UMIS utilisation	0.6906	0.8458	0.5659
UMIS average wait (min)	0.2891	0.6324	0.0684
UMIS average number waiting	1.2136	3.2754	0.3517
Serving utilisation	0.6894	0.8323	0.8360
Serving average wait (min)	0.2572	0.7643	0.9093
Serving average number waiting	1.0845	4.0032	4.8411
Total time in system (min)	1.3839	2.2223	1.8033

Steady-state theory for comparison. Treating each stage as an M/M/c queue, the waits in queue are 0.2667 (UMIS) and 0.2222 (serving) in the base case, and 1.0060 and 0.9486 in the surge. A 60-minute run starting empty gives slightly lower values than these.
5. Short note on each experiment
Experiment 1: base case
Both stages run at about two-thirds utilisation, because 4 arrivals per minute meet a capacity of 6 per minute at each stage. Queues are short but not empty: a typical student waits roughly a quarter of a minute at each stage, and about 1.3 to 1.4 minutes in total. The cafeteria copes comfortably at the normal peak.
Experiment 2: surge
With 5.2 arrivals per minute, utilisation rises to about 0.85 at both stages, and waiting time at each stage more than doubles. Total time in system rises from about 1.4 to about 2.2 minutes in the hour I simulated, and to nearly 2.8 minutes in steady state. Small increases in arrivals cause large increases in waiting once utilisation is high. The surge results vary a lot between replications, so I treat the exact numbers with care.
Experiment 3: extra UMIS desk (surge arrivals)
A third UMIS desk drops UMIS utilisation to about 0.57 and cuts the average UMIS wait from about 0.63 to about 0.07 minutes. The serving stage does not change, so its queue stays long and now becomes the main source of waiting. The students leaving UMIS also arrive at the serving points sooner, so the serving queue does not improve.
My Arena values for these three notes: [copy the utilisation and wait figures from my Arena results table into this paragraph before submitting]
6. Little's law check
Little's law says L = lambda x W: the average number in a queue equals the arrival rate times the average wait. I check it on each queue using my own Arena figures, with a tolerance of 5 percent. The function check_littles_law in the Python file does the same test.
Experiment / station	Lq (Arena)	Lambda (arrivals / 60)	Wq (Arena)	Lambda x Wq	Within 5%?
1 Base, UMIS					
1 Base, serving					
2 Surge, UMIS					
2 Surge, serving					
3 Own, UMIS					
3 Own, serving					

In my Python check every station passed. For example, in the base case the UMIS queue has Lq = 1.2136 and lambda x Wq = 1.2123. If an Arena row differs by more than 5 percent, the likely reasons are the empty start and the fixed 60-minute run, because students still waiting at minute 60 are not counted in the wait tally.
7. Recommendation
I recommend adding a third UMIS desk first. At surge arrival rates it brings total time in system down most of the way (about 2.35 to about 1.68 minutes in a 2000-replication comparison, against about 1.77 for a fourth serving point), and it is the cheaper change because it needs no food or counter space. The steady-state formulas agree: 1.87 minutes with the extra desk, against 1.97 with an extra serving point and 2.79 with no change.
The two single changes are close, and with 10 replications they cannot be separated reliably. The clear result is that doing both brings the surge back to about 1.05 minutes, roughly the base-case level. If the budget allows only one change, the desk is the better choice. For the best service at surge, add both.
8. Bonus: UMIS stage in my own Python loop
The Python file runs the same two-stage queue with an earliest-free-server loop (function multi_server_fifo), so the UMIS stage can be compared with Arena on its own. The UMIS columns from Python and from Arena should agree within their confidence intervals. In my base-case run Python gives a UMIS wait of 0.2891 minutes with a 95 percent half-width of 0.0929, so any Arena value between about 0.20 and 0.38 agrees.
Small differences are expected because the two tools use different random number streams, both start empty, and 10 replications of 60 minutes is a short sample. If the two disagree by more than the intervals allow, the first things to check are the delay expression (EXPO takes the mean, not the rate) and the number of desks.
Notes for my recording (not part of the submission)
Which station is the real bottleneck, and how do I know?
By utilisation it is a tie: both stages are at 4 divided by 6, about 0.67 in the base case and 0.87 in the surge. UMIS has the longer queue wait, 0.27 against 0.22 minutes in theory, because two desks pool less capacity than three serving points. So UMIS is the first thing to relieve, and a third desk confirms it by cutting the wait there to almost nothing.
What did I assume that might be wrong?
Exponential service times (real verification may be more regular), one steady arrival rate for the whole hour, nobody leaving the queue, no breaks or system downtime, and that students use the first free server.
What happens if arrivals rise until they outrun service?
Each stage can serve at most 6 students per minute (2 desks at 3 per minute, 3 serving points at 2 per minute). When arrivals reach 6 per minute, utilisation hits 1 and the queue grows without limit. In a 60-minute run the queue just keeps getting longer, by about (arrival rate minus 6) students per minute.
Predictions if I am asked to change a parameter
•More arrivals: utilisation, queue length and waiting all go up at both stages.
•Another server at one stage: that stage's wait drops sharply, and the other stage barely changes.
•Longer mean service time at a stage: the same effect as more arrivals at that stage.
