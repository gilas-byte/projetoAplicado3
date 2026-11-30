"""Desafio 6 da Aula 8: backups do Radar ENEM em object storage S3 (emulador local floci).

Uso:  python objeto_s3.py BACKUP_V1 BACKUP_V2
Precisa do boto3 e de um S3 em http://127.0.0.1:4566 (docker run -p 127.0.0.1:4566:4566 floci/floci).
S3_LAB_ACCESS_KEY e S3_LAB_SECRET_KEY definem as credenciais. O padrao "test" e o valor
publico e ficticio aceito pelo emulador, nao uma conta real.
"""

import hashlib
import os
import sys
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

s3 = boto3.client("s3", endpoint_url="http://127.0.0.1:4566", region_name="us-east-1",
                  aws_access_key_id=os.environ.get("S3_LAB_ACCESS_KEY", "test"),
                  aws_secret_access_key=os.environ.get("S3_LAB_SECRET_KEY", "test"))
BUCKET, CHAVE = "radar-enem-backups", "backups/artefatos.tar.gz"


def sha(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def tentar(rotulo, funcao, **kw):
    try:
        resposta = funcao(**kw)
        print(f"{rotulo}: ok")
        return resposta
    except ClientError as erro:
        print(f"{rotulo}: nao suportado ou recusado ({erro.response['Error'].get('Code')})")
        return None


v1, v2 = (Path(p) for p in sys.argv[1:3])
s3.create_bucket(Bucket=BUCKET)
print("bucket criado:", BUCKET)
tentar("versionamento ativado", s3.put_bucket_versioning, Bucket=BUCKET,
       VersioningConfiguration={"Status": "Enabled"})
print("estado do versionamento:", s3.get_bucket_versioning(Bucket=BUCKET).get("Status"))
tentar("bloqueio de acesso publico", s3.put_public_access_block, Bucket=BUCKET,
       PublicAccessBlockConfiguration={"BlockPublicAcls": True, "IgnorePublicAcls": True,
                                       "BlockPublicPolicy": True, "RestrictPublicBuckets": True})

for arquivo in (v1, v2):
    dados = arquivo.read_bytes()
    r = s3.put_object(Bucket=BUCKET, Key=CHAVE, Body=dados, Metadata={"sha256": sha(dados)})
    print(f"enviado {arquivo.name}: {len(dados) / 1e6:.1f} MB, versao {r.get('VersionId')}")

print("\nversoes de", CHAVE)
versoes = s3.list_object_versions(Bucket=BUCKET, Prefix=CHAVE).get("Versions", [])
for v in versoes:
    print(f"  {v['VersionId']}  {v['Size'] / 1e6:.1f} MB  atual={v['IsLatest']}  {v['LastModified']:%H:%M:%S}")

print("\ndownload e conferencia")
locais = {sha(v1.read_bytes()): v1.name, sha(v2.read_bytes()): v2.name}
for v in versoes:
    corpo = s3.get_object(Bucket=BUCKET, Key=CHAVE, VersionId=v["VersionId"])
    h = sha(corpo["Body"].read())
    print(f"  versao {v['VersionId'][:8]}: sha256 {h[:16]}... = {locais.get(h, 'NENHUM ARQUIVO LOCAL')}"
          f" (metadado {corpo['Metadata'].get('sha256', '')[:16]}...)")

regras = {"Rules": [
    {"ID": "versoes-antigas-30-dias", "Status": "Enabled", "Filter": {"Prefix": "backups/"},
     "NoncurrentVersionExpiration": {"NoncurrentDays": 30}},
    {"ID": "exports-7-dias", "Status": "Enabled", "Filter": {"Prefix": "exports/"},
     "Expiration": {"Days": 7}},
]}
print()
if tentar("regras de ciclo de vida", s3.put_bucket_lifecycle_configuration, Bucket=BUCKET,
          LifecycleConfiguration=regras):
    for regra in s3.get_bucket_lifecycle_configuration(Bucket=BUCKET)["Rules"]:
        print("  regra lida de volta:", regra["ID"])
