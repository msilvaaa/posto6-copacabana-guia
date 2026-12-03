# Tempos dos aeroportos até o prédio

Destino: Rua Raul Pompéia, 131, Copacabana, Rio de Janeiro. Origens: Santos Dumont (SDU) e Galeão (GIG, Terminal 2). Estimativas de carro com trânsito, exibidas em HH:MM.

Somente o botão “Tempo percurso” dispara a consulta. Entrar, recarregar, retornar do Maps, focar a aba e o tempo decorrido não geram requisições. Cada clique solicita uma atualização das duas rotas pela Google Routes API, sem reaproveitar uma estimativa anterior como nova consulta.

A última consulta válida de cada aeroporto é mantida no navegador, com a data e a hora originais no fuso de Brasília, inclusive após reabrir a página no mesmo navegador. Só uma resposta válida atualiza seu tempo e carimbo. Falhas preservam o resultado anterior. Em um navegador sem histórico, os valores aparecem após a primeira consulta pelo botão.

A credencial GOOGLE_MAPS_ROUTES_API_KEY fica no servidor, como segredo da produção do Cloudflare Pages. Nenhuma localização ou credencial do visitante é enviada. Os links externos continuam funcionando independentemente da consulta da API. O resultado da API pode diferir da rota selecionada no aplicativo Maps.

## Passo a passo de ativação

1. Abra o [Google Cloud Console](https://console.cloud.google.com/) e crie ou selecione um projeto.
2. Em **Faturamento**, vincule uma conta de faturamento. O serviço pode gerar cobrança conforme o uso.
3. Abra a [Routes API](https://console.cloud.google.com/apis/library/routes.googleapis.com) nesse projeto e clique em **Ativar**.
4. Em [Credenciais](https://console.cloud.google.com/apis/credentials), escolha **Criar credenciais → Chave de API**. Edite a chave e restrinja o acesso à **Routes API**. Ela será usada no servidor, não no navegador; não configure uma restrição de referenciador HTTP como se fosse uma chave pública do site.
5. No Cloudflare, abra **Workers e Pages → posto6-copacabana-guia → Configurações → Variáveis e segredos**, no ambiente **Produção**. Crie um segredo chamado `GOOGLE_MAPS_ROUTES_API_KEY` e coloque a chave como valor.
6. Salve e faça uma nova publicação para aplicar o segredo. O endpoint passa a consultar os tempos automaticamente, sem alterar as páginas ou expor a chave.

Não envie a chave em conversas nem a inclua no código.

Ao abrir “Ver trajeto” e retornar ao guia, o navegador solicita uma nova consulta de trânsito, mesmo dentro dos 30 minutos. O resultado é obtido pela Routes API e pode diferir da rota escolhida no aplicativo Google Maps; o site não lê dados da navegação externa. As aberturas comuns continuam aproveitando o cache.
