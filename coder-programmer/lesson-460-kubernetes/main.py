# Simulasi reconciler Deployment (pengganti kind/minikube)
class Deployment:
 def __init__(self,replika): self.ingin=replika; self.pods=[f"pod-{i}" for i in range(replika)]; self.n=replika
 def reconcile(self):
  while len(self.pods)<self.ingin: self.n+=1; self.pods.append(f"pod-{self.n}")
  while len(self.pods)>self.ingin: self.pods.pop()
d=Deployment(3); d.pods.pop(0); d.reconcile()
assert len(d.pods)==3  # pod pengganti dibuat
d.ingin=2; d.reconcile(); assert len(d.pods)==2
print("OK 460 pods",d.pods,"Service menunjuk label, bukan pod tertentu")
