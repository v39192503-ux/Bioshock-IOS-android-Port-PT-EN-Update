# BioShock iOS/Android Port — PT-BR Update | By VER40

Fork não oficial de localização PT-BR do launcher/interface do BioShock Port. O port original e seu trabalho-base pertencem a FrenchFritheFish.

## Última versão PT-BR publicada: v0.9.100

- [Baixar APK ARM64 (64 bits)](https://github.com/v39192503-ux/Bioshock-IOS-android-Port-PT-EN-Update/releases/download/v0.9.100-ptbr/BioShock-Port-cloud-v0.9.100-64bit-PT-BR-VER40.apk)
- [Baixar APK ARM32 (32 bits)](https://github.com/v39192503-ux/Bioshock-IOS-android-Port-PT-EN-Update/releases/download/v0.9.100-ptbr/BioShock-Port-cloud-v0.9.100-32bit-PT-BR-VER40.apk)
- [Abrir Release v0.9.100-ptbr](https://github.com/v39192503-ux/Bioshock-IOS-android-Port-PT-EN-Update/releases/tag/v0.9.100-ptbr)

A Release mantém apenas os dois APKs e um ZIP de suporte. Relatórios, hashes, changelog, assinatura e source da versão estão organizados em [release-artifacts/v0.9.100/](release-artifacts/v0.9.100/).

**Compatibilidade:** o upstream v0.9.100 mudou o package Android de `com.bioshockport.cloud` para `com.bioshockport.app`. Portanto, esta versão é instalada como um aplicativo separado e não atualiza por cima das versões anteriores com o package antigo.

## Organização do repositório

- `.github/workflows/`: automação de auditoria, tradução, assinatura e publicação.
- `patch-kit/bioshock_patcher_project/`: código do patcher, glossários, testes e certificado público.
- `patch-kit/assets/`: imagens de referência e identidade visual.
- `release-artifacts/vX.Y.Z/`: documentação, relatórios e snapshot de source separados por versão.
- `CHANGELOG_PT-BR.md`: histórico cumulativo, versões novas no topo.
- `APK_ASSINATURA_E_HISTORICO_PT-BR.md`: histórico da identidade de assinatura.

Arquivos temporários ficam em `future-version/` durante o workflow e não devem ser commitados. APKs originais, dados do jogo e chave privada nunca entram no repositório público.

## Atualizações futuras

Use o workflow **BioShock PT-BR universal update** em GitHub Actions. Sempre processar ARM32 e ARM64 da mesma versão upstream, revisar textos seguros novos, preservar os glossários anteriores, verificar a assinatura estável e executar todos os testes antes de publicar.

A cada versão, o workflow deve criar `release-artifacts/vX.Y.Z/`, armazenar ali os relatórios e gerar um único ZIP de suporte. A Release deve ter exatamente três assets: ARM32, ARM64 e o ZIP de suporte. Consulte [AI_UPDATE_GUIDE_PT-BR.md](AI_UPDATE_GUIDE_PT-BR.md) e [FUTURE_UPDATE_GUIDE_PT-BR.md](patch-kit/bioshock_patcher_project/FUTURE_UPDATE_GUIDE_PT-BR.md).

## Assinatura

O secret privado `BIOSHOCK_SIGNING_KEY_B64` é usado apenas pelo GitHub Actions. Nunca publicar a chave privada. O certificado público de verificação está em `patch-kit/bioshock_patcher_project/signing/signing_cert.pem`.

Fingerprint SHA-256 estável:
`aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`.

## Instalação e suporte

Tutorial: https://github.com/v39192503-ux/Bioshock-IOS-android-Port-PT-EN-Update/releases/tag/ptbr-launcher-update-1

Problemas no port original: https://discord.com/invite/XbbkNR3Rf

## Créditos

- Port original: FrenchFritheFish — https://youtube.com/@frenchfrithefish
- Tradução PT-BR e empacotamento: By VER40

Fork não oficial. Não inclui dados do jogo. Use seus próprios arquivos de jogo legalmente obtidos quando necessário.
