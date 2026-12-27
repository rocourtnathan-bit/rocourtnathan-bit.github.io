from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, os
k=Kokoro('kokoro.onnx','voices.bin'); os.makedirs('vo',exist_ok=True)
L=dict(a=("Hey. I'm Sam.",.95),b=("I take things apart.",1),c=("Point at any piece, and I'll tell you what it does.",1.08),d=("No mouse. Just your hands.",1),e1=("Pinch to grab.",1),e2=("Open palm, to turn.",1.02),e3=("Two hands to zoom.",1),f=("Build a whole PC. Piece, by piece.",1),g=("And I don't stop at computers.",1.02),h=("Everything runs right in your browser. Your camera feed never leaves the page.",1.05),i=("I'm Sam. Come take something apart.",.97))
for n,(t,s) in L.items():
    a,sr=k.create(t,voice='am_michael',speed=s,lang='en-us')
    nz=np.where(abs(a)>.01)[0]; a=a[max(0,nz[0]-400):nz[-1]+2400]; sf.write(f'vo/{n}.wav',a,sr); print(n,round(len(a)/sr,2),t)
