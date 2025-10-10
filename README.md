# selenium-keda
```
kubectl create -f selenium-hub-deployment.yaml
kubectl create -f selenium-hub-svc.yaml
kubectl create -f selenium-node-chrome-deployment.yaml

wget https://github.com/kedacore/keda/releases/download/v2.18.0/keda-2.18.0.yaml
kubectl create -f keda-2.18.0.yaml
```