# Domínio definitivo do guia

Após o encerramento do projeto antigo, este Worker serve o conteúdo do Pages
em **https://posto6copacabana.com.br**, sem acrescentar `/guia` aos caminhos.

- `/` abre `/pt/`.
- Idiomas: `/pt/`, `/es/` e `/en/`.
- `/eua` e `/eua/*` encaminham para `/en/` e `/en/*`.
- `/guia` e `/guia/*` estão desativados (HTTP 410).
- `www` encaminha ao domínio principal. A URL `workers.dev` e as prévias do Worker estão desativadas.
- Imagens, estilos, JavaScript, dados e APIs são servidos nos caminhos originais.

## Configuração

O Worker `posto6-guia-router` recebe a rota `posto6copacabana.com.br/*` e as rotas
anteriores de subdomínios e `/guia*`. Os registros DNS precisam estar com proxy
ativado. Não é necessário trocar nameservers ou transferir o domínio.

A origem de conteúdo continua sendo `posto6-copacabana-guia.pages.dev`, com suas
publicações automáticas pelo GitHub. Alterações de conteúdo continuam no mesmo
repositório; mudanças neste Worker exigem uma implantação separada pela API ou
com `npx wrangler deploy` nesta pasta, na conta correta.

O Worker não encaminha cookies ou credenciais do visitante à origem pública.
HTML, dados, APIs, erros e respostas privadas não entram no cache do Worker.
Arquivos visuais públicos podem ser reutilizados por cinco minutos, com versão
própria na chave de cache. Caminhos e datas não recebem mais o prefixo `/guia`.

## Cloudflare Workers Builds

O arquivo `wrangler.jsonc` na raiz permite executar `npx wrangler deploy`
sem parâmetros no projeto conectado `posto6-copacabana-guia`. Ele aponta para
o mesmo roteador e preserva as rotas, o Durable Object e sua migração.
A configuração desta pasta continua disponível para implantações explícitas.

Nos comandos do Cloudflare, o campo de build pode ficar vazio e o comando de
implantação pode ser `npx wrangler deploy`. Caso o painel ainda execute também
o comando explícito durante o build, ambas as etapas encontram a configuração
do roteador; a etapa de build pode ser removida depois para evitar duplicação.

## Verificação da migração

Confira a raiz, os três idiomas, a troca de idiomas, as imagens e fontes, os links
dos estabelecimentos, as APIs e os redirecionamentos de `/eua` e `www`, e a desativação de `/guia/*` e `workers.dev`.
O domínio definitivo usa o certificado HTTPS já emitido pela Cloudflare.

## Reversão

Antes da migração, salve o script ativo, as configurações do Worker, as rotas e os
registros DNS. A reversão do Worker usa o script salvo; a rota nova da raiz pode
ser removida sem alterar os DNS. O projeto antigo não é reativado por essa ação.
