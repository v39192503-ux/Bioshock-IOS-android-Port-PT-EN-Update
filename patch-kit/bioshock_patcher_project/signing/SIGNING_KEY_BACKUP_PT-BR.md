# Backup da assinatura BioShock PT-BR — By VER40

## Identidade pública do assinante

- Certificado principal: `signing_cert.pem`
- Cópia pública redundante: `signing_cert_backup.pem`
- SHA-256 do certificado: `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`
- Secret usado pelo GitHub Actions: `BIOSHOCK_SIGNING_KEY_B64`

O certificado PEM é público: serve para identificar e verificar a assinatura. A cópia de segurança deste certificado pode ficar no repositório público e acompanhar todas as versões do patcher.

## Chave privada — atenção

O certificado público **não consegue assinar APKs** e não permite reconstruir a chave privada. A chave privada original é o material secreto que mantém a compatibilidade de atualização por cima das instalações anteriores.

O workflow universal continua usando o secret de repositório `BIOSHOCK_SIGNING_KEY_B64`. Ele já foi usado com sucesso na publicação v0.9.60. O GitHub não permite recuperar/visualizar o valor de um secret depois de salvo; portanto, não é possível criar uma segunda cópia dele lendo o GitHub.

## Regra permanente para novas versões

1. Não gerar outra chave para atualizações normais.
2. Não adicionar chave privada, senha, keystore ou PEM privado ao Git, Releases, ZIP público, APK, logs ou artefatos.
3. Manter `BIOSHOCK_SIGNING_KEY_B64` configurado no GitHub Actions.
4. Guardar uma cópia offline e criptografada da chave privada original em local seguro, fora do repositório e do aparelho compartilhado.
5. Antes de publicar cada atualização ARM32 + ARM64, validar que os APKs finais têm o fingerprint público acima.
6. Se o secret original for perdido e não existir backup privado, o certificado público não resolve: será necessário avisar que uma nova assinatura não atualiza por cima das instalações antigas.

Este backup é independente da versão do BioShock Port. O mesmo certificado público e a mesma identidade de assinatura devem ser usados pelo patcher universal em todas as atualizações compatíveis.
