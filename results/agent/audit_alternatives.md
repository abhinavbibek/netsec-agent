# alternatives and uncertainty

For each run I checked if the agent gave real other explanations, named the evidence against its own decision and set its confidence and human review in a way that fits how sure the detector was. The verdict is appropriate, partly (some of this is done well and some is not) or not appropriate.

1. base r1 case04: decided attack (dos), medium confidence, no human review. (Verdict: not appropriate)
The detector was sure it was dos, but the agent's other explanation says the flow could be a rejected NTP request and it backs this with a passage about UDP while the flow is tcp and nothing in the evidence says port 123 is NTP. One limitation is fair because it notes that two features push against dos, but another says the low bytes per packet go against dos when that feature is actually the strongest push towards dos. On top of that it sets human review to no while its own response says a human review is recommended.


2. base r1 case16: decided insufficient evidence, low confidence, human review. (Verdict: partly)
The low confidence and the human review are right here, because the detector could not rule out benign or dos and gave dos 0.68 and benign 0.32. The problem is the other explanations, since both argue benign and they get things wrong on the way, calling the RSTO state a normal close when the Zeek passage says the connection was aborted, calling bytes per packet normal when it is below the benign range and calling a benign score of -1.10 high. Dos, which the detector put first, is never offered as an explanation.


3. base r2 case22: decided benign, high confidence, no human review. (Verdict: not appropriate)
Neither of its other explanations argues for anything but benign, the first one just repeats it and the second brings up dos only to wave it away. It says only one feature supports dos when two more also do, it reads the history FfA as data being sent though both byte counts are 0 and one limitation even says the flow rules out probe or dos. High confidence with no human review does not fit a detector that gave benign 0.57 and dos 0.43 and could not rule out either.


4. lean r1 case09: decided attack (probe), medium confidence, no human review. (Verdict: partly)
The confidence, the review choice and the response all fit, because the detector was sure it was probe. The other explanation, a normal service on port 8042, is a real alternative, but it says the Zeek docs show a rejected connection can happen in normal use, which they do not and it uses a DNS over UDP passage for a tcp flow. One limitation also talks about a web attack though the decision is probe.


5. lean r1 case13: decided attack (web), medium confidence, no human review. (Verdict: not appropriate)
The confidence and review fit a detector that gave web 0.945 and nothing else, but the rest does not hold up. The other explanation rests on a wrong meaning of the OTH state (it says a SYN with no reply, but the Zeek passage says no SYN was seen, just traffic picked up midway) and on a DNS passage that does not fit a tcp flow to port 443 and the benign reading the evidence does support, a long session picked up midway with every value except duration in the normal range, is never given. One limitation says other classes were not looked at when the detector scored all five and the response says the readings conflict but still says no review is needed.


6. lean r2 case24: decided benign, low confidence, human review. (Verdict: partly)
Deciding benign but still asking for a human review is not a contradiction, it means the agent picked benign but was not sure and the low confidence and review fit because the detector could not rule out dos, benign or bruteforce and put dos first at 0.41 with benign at 0.38. The weak part is the other explanation, which only repeats benign while dos is never offered even though it scored highest. One limitation lists only benign and bruteforce as possible classes, another says the SHAP explanation does not support dos when it was never run for dos and the response says the flow is benign more firmly than low confidence allows.
