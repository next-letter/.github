# .github

O repositório público da organização NextLetter no GitHub. O que ele faz:

| Arquivo | O que vira |
| --- | --- |
| [`profile/README.md`](profile/README.md) | O perfil público da organização |
| [`SECURITY.md`](SECURITY.md) | A política de segurança de todos os repositórios da organização |

## Cuidado: tudo aqui é público, e parte vale para a organização inteira

O GitHub usa os arquivos deste repositório como padrão de todo repositório da organização que não tenha o seu. Por isso:

- nada entra aqui sem ser lido por uma pessoa;
- nenhum modelo de issue ou de pull request mora aqui, porque passaria a valer para todos os repositórios;
- nenhuma imagem ou script é carregado de fora: os banners são SVG deste repositório, sem script.

## O check

`bin/check.py` roda antes de cada push e recusa o que nunca deve chegar a um repositório público: link quebrado, algo com cara de segredo, e-mail, identificador de issue, endereço privado, caminho de máquina, link para ferramenta interna, SVG com script ou com algo carregado de fora, e modelos de issue ou de pull request.

Ele lê padrões, não sentido. Uma frase que conta demais passa por ele: por isso a leitura de uma pessoa vem antes de qualquer merge.

Para rodar à mão: `python3 bin/check.py`.
