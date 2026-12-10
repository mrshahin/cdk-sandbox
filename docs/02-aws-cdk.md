AWS CDK - Persoonlijk handboek
Omgeving
AWS-profiel: sandbox AWS-regio: eu-central-1

1. AWS-account controleren
aws sts get-caller-identity --profile sandbox
Doel: Controleren met welk AWS-account we verbonden zijn.

Veiligheid: Alleen lezen.

2. CDK-stacks bekijken
cdk ls --profile sandbox
Doel: Tonen welke stacks onze CDK-applicatie definieert.

Veiligheid: Geen deployment.

3. CloudFormation-template genereren
cdk synth SandboxCiCdStack --profile sandbox
Doel: Python CDK-code omzetten naar CloudFormation.

Veiligheid: Geen deployment.

4. Verschillen bekijken
cdk diff SandboxCiCdStack --profile sandbox
Doel: Vergelijken met de bestaande AWS-infrastructuur.

Veiligheid: Geen deployment.

5. Stack deployen
cdk deploy SandboxCiCdStack --profile sandbox
Doel: AWS-resources aanmaken of wijzigen.

WAARSCHUWING: Dit commando verandert AWS-resources en kan kosten veroorzake



6\. Projectstructuur

Projectlocatie: C:\\cdk-sandbox



app.py: Startpunt van de CDK-applicatie.

cdk.json: Configuratie voor het starten van CDK.

requirements.txt: Python-afhankelijkheden.

stack/ec2\_stack.py: EC2-infrastructuur.

stack/cicd\_stack.py: CI/CD-infrastructuur.

docs/: Persoonlijke documentatie.

7\. GitHub en CodeConnections

GitHub-repository: mrshahin/cdk-sandbox Branch: main



AWS CodeConnections wordt gebruikt om GitHub veilig met CodePipeline te verbinden.



Authenticatie verloopt via de GitHub App. Een persoonlijk GitHub-token is niet nodig voor deze verbinding.



8\. CI/CD-architectuur

De pipeline bestaat uit drie stages:



GitHub Source Haalt de broncode op uit GitHub.



Manual Approval Wacht op handmatige goedkeuring.



CodeBuild Voert de CDK-deployment uit.



Pipeline: SandboxCdkPipeline Pipeline type: V2



CodeBuild:



Python 3.12

Node.js 24

Ubuntu Standard 7.0

Deploymentdoel: SandboxEc2Stack



9\. AWS-beveiliging

AWS-account: 730335447309 Regio: eu-central-1 AWS-profiel: sandbox



Gebruik bij deployments altijd expliciet:



\--profile sandbox



De CodeBuild-rol gebruikt CDK-bootstraprollen voor het uitvoeren van deployments.



IAM-rechten moeten vóór deployment worden gecontroleerd.



ACC en PROD mogen niet worden gewijzigd tijdens Sandbox-tests.



10\. AWS-kosten

Mogelijke kosten:



CodePipeline

CodeBuild

EC2

EBS

S3

Publieke IPv4-adressen

Secrets Manager

Controleer de kosten vóór deployment.



11\. Sandbox opruimen

Na afloop van de test moeten de aangemaakte resources worden verwijderd.



Voorbeeldcommando's:



cdk destroy SandboxEc2Stack --profile sandbox



cdk destroy SandboxCiCdStack --profile sandbox



WAARSCHUWING: Controleer eerst de resources en afhankelijkheden.



CDK destroy verwijdert niet automatisch alle resources die buiten CDK zijn aangemaakt.

