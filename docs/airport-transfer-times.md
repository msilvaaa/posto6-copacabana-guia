# Consulta compartilhada dos aeroportos

O Worker posto6-guia-router armazena a última consulta em um Durable Object SQLite, vinculado como AIRPORT_CONSULTATION_STORE. Um único objeto de nome airport-consultation atende todos os aparelhos e idiomas, com armazenamento persistente e leitura consistente. Cada aeroporto mantém a data real da sua consulta.

Somente o botão Tempo percurso aciona a Routes API. Abrir, recarregar ou retornar à página apenas lê o registro compartilhado; a tela sincroniza a cada 15 segundos enquanto estiver visível. Essas leituras não consultam o Google. Não há armazenamento de estimativas em localStorage. Uma nova visita em outro aparelho recebe o mesmo resultado central, mesmo após 30 minutos.

O botão consulta o servidor Pages, que mantém a chave privada do Google. O Worker salva apenas os resultados válidos; uma falha parcial preserva a consulta anterior da rota que falhou, e respostas antigas não sobrescrevem resultados mais novos. As datas aparecem no fuso de Brasília, e as durações em HH:MM.

A configuração do Durable Object e a migração estão em deployment/guia/wrangler.jsonc. Alterações no Worker exigem implantação separada; o frontend continua sendo publicado pelo Pages/GitHub.

## Passo a passo de ativação

1. Abra o [Google Cloud Console](https://console.cloud.google.com/) e crie ou selecione um projeto.
2. Em **Faturamento**, vincule uma conta de faturamento. O serviço pode gerar cobrança conforme o uso.
3. Abra a [Routes API](https://console.cloud.google.com/apis/library/routes.googleapis.com) nesse projeto e clique em **Ativar**.
4. Em [Credenciais](https://console.cloud.google.com/apis/credentials), escolha **Criar credenciais → Chave de API**. Edite a chave e restrinja o acesso à **Routes API**. Ela será usada no servidor, não no navegador; não configure uma restrição de referenciador HTTP como se fosse uma chave pública do site.
5. No Cloudflare, abra **Workers e Pages → posto6-copacabana-guia → Configurações → Variáveis e segredos**, no ambiente **Produção**. Crie um segredo chamado `GOOGLE_MAPS_ROUTES_API_KEY` e coloque a chave como valor.
6. Salve e faça uma nova publicação para aplicar o segredo. O endpoint passa a consultar os tempos automaticamente, sem alterar as páginas ou expor a chave.

Não envie a chave em conversas nem a inclua no código.

Ao abrir “Ver trajeto” e retornar ao guia, o navegador solicita uma nova consulta de trânsito, mesmo dentro dos 30 minutos. O resultado é obtido pela Routes API e pode diferir da rota escolhida no aplicativo Google Maps; o site não lê dados da navegação externa. As aberturas comuns continuam aproveitando o cache.
