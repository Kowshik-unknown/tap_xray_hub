# Tap-to-X-Ray

A browser-based prototype that combines phone camera object detection with
microphone tap analysis and streams results to a laptop dashboard.

## Run locally

Install Python 3.10 or later, then install the dependencies and start the
server:

```bash

python server.py

#run this if you terminal shows error
python -m pip install fastapi uvicorn
```

Open `http://localhost:8000/dashboard` on the laptop. Open
`http://<laptop-ip>:8000/phone` on the phone. The phone browser may require
HTTPS to grant camera and microphone access.

The phone page loads its vision library and model from the internet.
