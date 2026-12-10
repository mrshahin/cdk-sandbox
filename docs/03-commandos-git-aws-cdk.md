# Persoonlijk handboek: Git, PowerShell en AWS CDK

**Project:** `C:\cdk-sandbox`  
**AWS-profiel:** `sandbox`  
**Account:** `730335447309`  
**Regio:** `eu-central-1`

> Werk vanuit `C:\cdk-sandbox` met `(.venv)` actief. Bij deploy en destroy altijd expliciet `--profile sandbox` gebruiken. Controleer vóór ingrijpende acties het account. De commando’s hieronder zijn voorbeelden om zelf uit te voeren, niet automatisch uitgevoerde acties.

## 1. Begin van een nieuwe PowerShell-sessie

| Commando | Betekenis | AWS-kosten |
|---|---|---|
| `cd C:\cdk-sandbox` | Naar de lokale projectmap gaan. | € 0 |
| `.\.venv\Scripts\Activate.ps1` | Python-virtuele omgeving activeren. | € 0 |
| `aws sso login --profile sandbox` | Aanmelden via IAM Identity Center. | € 0 |
| `aws sts get-caller-identity --profile sandbox` | Controleren welke AWS-account en rol actief zijn. Verwacht account `730335447309`. | € 0 |
| `aws configure get region --profile sandbox` | Ingestelde regio bekijken; verwacht `eu-central-1`. | € 0 |

## 2. Git: wat gebeurt waar?

- **Working directory:** je lokale bestanden die je bewerkt.
- **Staging area:** geselecteerde bestandsversies voor de volgende commit.
- **Commit:** lokaal opgeslagen momentopname.
- **Push:** commits uploaden naar GitHub. Een actieve pipeline kan hierdoor starten.

| Commando | Betekenis | AWS-kosten |
|---|---|---|
| `git status --short` | `M` gewijzigd, `A` staged/toegevoegd, `??` niet bijgehouden. | € 0 |
| `git ls-files` | Bestanden die Git al bijhoudt. | € 0 |
| `git add app.py stack/ec2_stack.py stack/cicd_stack.py stack/__init__.py docs/02-aws-cdk.md` | Alleen deze bestanden voor commit selecteren. | € 0 |
| `git diff --cached --name-only` | Bestandsnamen in staging area tonen. | € 0 |
| `git diff --cached --stat` | Samenvatting van staged wijzigingen. | € 0 |
| `git diff --cached` | Inhoudelijke staged wijzigingen bekijken; controleer op geheimen. | € 0 |
| `git check-ignore -v stack/ec2_stack.py` | Controleren of en waarom Git een bestand negeert. Geen uitvoer betekent doorgaans niet genegeerd. | € 0 |
| `git commit -m "Update Sandbox CDK pipeline and documentation"` | Staged wijzigingen lokaal vastleggen. | € 0 |
| `git remote -v` | GitHub-fetch- en pushadres controleren. | € 0 |
| `git push origin main` | Commits naar GitHub uploaden. | Push zelf € 0; actieve pipeline kan kosten maken. |
| `git log -1 --oneline` | Laatste commit bekijken. | € 0 |

**Niet meenemen:** `scripts/` en `app.py.backup` tenzij later bewust besloten. Voeg nooit credentials, `.env`, tokens of private keys toe.

## 3. CDK: lokale code en AWS onderscheiden

| Commando | Betekenis | Kosten / impact |
|---|---|---|
| `cdk ls --profile sandbox` | Stacks tonen die de lokale CDK-app definieert; niet per se bestaande AWS-stacks. | Geen deployment; mogelijk AWS-read calls. |
| `cdk synth SandboxCiCdStack --profile sandbox` | Lokale CloudFormation-template maken in `cdk.out/`. | Geen resources aangemaakt; mogelijk AWS-read calls. |
| `cdk diff SandboxCiCdStack --profile sandbox --no-change-set` | Geplande wijzigingen tonen zonder CloudFormation-change set. `[+]` is toevoegen. | Geen deployment; read calls. |
| `cdk deploy SandboxCiCdStack --profile sandbox` | Pipeline, CodeBuild, artifactbucket en IAM-resources echt aanmaken of wijzigen. | **Kan AWS-kosten veroorzaken.** |
| `cdk destroy SandboxEc2Stack --profile sandbox` | Door deze stack beheerde EC2-resources verwijderen. | Verwijdert resources; restkosten mogelijk. |
| `cdk destroy SandboxCiCdStack --profile sandbox` | Pipeline-stack verwijderen. | Verwijdert resources; controleer resterende kosten. |

**Let op:** De CI/CD-pipeline heeft stages **GitHub → Manual Approval → CodeBuild Deploy**. Na goedkeuring kan de EC2-stack worden uitgerold. De eerste pipeline-run kan al bij aanmaak starten.

## 4. PowerShell en Python: veilige controles

| Commando | Betekenis | AWS-kosten |
|---|---|---|
| `Get-Content .\app.py` | Bestand lokaal lezen. | € 0 |
| `Get-ChildItem .\docs -Recurse -File` | Documentatiebestanden opsommen. | € 0 |
| `Select-String -Path .\stack\cicd_stack.py -Pattern "add_to_role_policy" -Context 0,22` | IAM-code met context bekijken. | € 0 |
| `py -3.12 -m py_compile .\stack\ec2_stack.py .\stack\cicd_stack.py` | Python-syntaxis controleren (kan `__pycache__` maken). | € 0 |
| `Get-ChildItem Env:AWS* | Select-Object Name` | Namen van AWS-omgevingsvariabelen tonen, zonder geheime waarden. | € 0 |

## 5. IAM: alleen-lezen controles

| Commando | Betekenis | AWS-kosten |
|---|---|---|
| `aws iam list-roles --profile sandbox --query "Roles[?starts_with(RoleName, 'cdk-hnb659fds-')].[RoleName,Arn]" --output table` | CDK-bootstraprollen tonen. | € 0 |
| `aws iam get-role --role-name cdk-hnb659fds-deploy-role-730335447309-eu-central-1 --profile sandbox --query "Role.AssumeRolePolicyDocument" --output json` | Trust policy van de deploymentrol lezen. | € 0 |

## 6. Veiligheidscheck vóór push en deployment

1. Controleer `git status --short` en `git diff --cached --name-only`.
2. Controleer staged wijzigingen op secrets. Een patrooncontrole is **geen volledige secretscan**.
3. Controleer dat `app.py`, `stack/` en `docs/` samen in de commit zitten.
4. Controleer GitHub remote: `mrshahin/cdk-sandbox`.
5. Controleer met STS dat je AWS-account `730335447309` is.
6. Voer `cdk synth` en `cdk diff --no-change-set` uit vóór deployment.
7. Controleer IAM-rechten, pipelinekosten en opruimroute.
8. Laat ACC en PROD ongemoeid.

## 7. Veelvoorkomende problemen

- **`There are expired AWS credentials in your environment`:** controleer conflicterende oude tijdelijke `[sandbox]`-credentials in `.aws\credentials`; verwijder nooit blind bestanden of ACC/PROD-profielen.
- **`Need to perform AWS calls ... no credentials`:** begin met `aws sts get-caller-identity --profile sandbox`; log zo nodig opnieuw in via SSO.
- **`git ls-files` mist `stack/`:** voeg benodigde Python-bestanden gericht toe en controleer staging.
- **`cdk synth` lukt:** bewijst dat templategeneratie werkt, niet dat IAM-rechten of deployment gegarandeerd slagen.

## 8. Kosten onthouden

CodePipeline V2, CodeBuild, EC2, EBS, S3, publieke IPv4 en Secrets Manager kunnen kosten veroorzaken. `cdk destroy` verwijdert niet automatisch resources die buiten de betreffende stack zijn gemaakt.
