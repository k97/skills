# Worked example: both passes

**Original:**
> Great question! Kubernetes liveness probes are a powerful mechanism that enables the kubelet to determine whether a container is healthy — and it's not just a health check, it's your first line of defense. When a probe fails, the container will be automatically restarted by the kubelet, ensuring that your application remains available. However, it's important to note that misconfigured probes could potentially cause cascading restarts, so parameters like `initialDelaySeconds` and `failureThreshold` should be carefully tuned.
>
> Get this right, and your cluster heals itself.

**Facts in the original:** Kubernetes liveness probes; the kubelet uses them to determine whether a container is healthy; when a probe fails, the kubelet restarts the container automatically; this keeps the application available; misconfigured probes can cause cascading restarts; so `initialDelaySeconds` and `failureThreshold` need careful tuning. "First line of defense" and "your cluster heals itself" are dressing, not facts.

**After Pass 1 (tells removed):** §22 opener, §16 "powerful mechanism", §8 dash, §1 "not just X", §15 "ensuring" rider, §4 "however, it's important to note", §9 "could potentially", §2 closer.
> Kubernetes liveness probes let the kubelet determine whether a container is healthy. When a probe fails, the container will be automatically restarted by the kubelet, which keeps your application available. Misconfigured probes can cause cascading restarts, so parameters like `initialDelaySeconds` and `failureThreshold` should be carefully tuned.

The chatbot is gone, but the text is still heavy: a passive actor, a "will" where nothing is in the future, and a cause and an instruction in one sentence.

**After Pass 2 (STE80 structure):** S6 active voice, S7 simple tense, S1 one idea per sentence, S14 instruction separate from description.
> A Kubernetes liveness probe tells the kubelet if a container is healthy. If the probe fails, the kubelet restarts the container automatically. This keeps the application available.
>
> A misconfigured probe can cause cascading restarts. For this reason, you should tune `initialDelaySeconds` and `failureThreshold` carefully.

Every fact stayed: Kubernetes, the kubelet, the health check, the automatic restart, availability, cascading restarts, both parameters and the careful tuning. Nothing was added. "Could potentially" became "can", not "will". "Should" stayed, because the source gives advice, not a command.
