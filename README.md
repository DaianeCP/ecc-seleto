# ecc-seleto

Plugin pessoal com uma seleção de agentes, comandos e skills do
[ECC](https://github.com/affaan-m/ECC) (v2.2.3, licença MIT, de Affaan Mustafa).

## Instalar

No Claude: **Personalizar → Plugins → + → Adicionar marketplace** e informe `DaianeCP/ecc-seleto`.
Depois instale o plugin **ecc-seleto**.

No Claude Code: `/plugin install ecc-seleto --marketplace DaianeCP/ecc-seleto`

## Conteúdo

**Agentes:** marketing-agent, seo-specialist, chief-of-staff

**Comandos:** /marketing-campaign, /save-session, /resume-session, /aside

**Skills:**
- Marketing e redes: content-engine, crosspost, marketing-campaign, market-research, article-writing, brand-discovery, seo
- Vídeo: video-editing, short-video-distribution
- 3D: blender-motion-state-inspection
- Legal: master-agreement-generator (requer `pandoc` para gerar .docx)
- Organização: google-workspace-ops
- Imóveis: gestao-imoveis (skill própria: locação e venda, contratos, cobrança, repasse, reajuste, vistoria, rescisão, planilha no Google Drive)

Agentes e comandos funcionam no Claude Code e no Cowork.

## Licença

MIT. Conteúdo original do ECC © Affaan Mustafa; skill `gestao-imoveis` © Daiane. Ver `LICENSE`.
