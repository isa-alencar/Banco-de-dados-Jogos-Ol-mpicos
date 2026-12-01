# Olimpíadas: Aplicação Streamlit (Trabalho Final de BD1, UFRJ, 2026-2)

Aplicação web em Streamlit para explorar dados de 120 anos de história olímpica (Atenas 1896 a Rio 2016), consultando um banco MySQL.

> **Atenção:** o script do banco (carga e modelo físico) foi **alterado** em relação à versão entregue na Parte 2. Usem sempre a versão mais recente do script do grupo (`<https://drive.google.com/drive/u/0/folders/1xUv4z4tu-EuK6UulVidBHehmOdxejgtE>`), e não a do relatório antigo. O banco precisa estar carregado e funcionando antes de rodar a aplicação. (modelo_fisico.sql)

## Tecnologias

| Item | Uso |
|---|---|
| Python 3.<x> | Linguagem da aplicação |
| Streamlit | Interface web e visualizações |
| pandas | Manipulação dos resultados das consultas |
| mysql-connector-python | Conexão com o MySQL |
| MySQL 8.0 ou superior | Banco de dados (as consultas usam funções de janela) |

## Como configurar o ambiente

### 1. Clonar o repositório

```bash
git clone https://github.com/isa-alencar/Banco-de-dados-Jogos-Ol-mpicos.git
cd Banco-de-dados-Jogos-Ol-mpicos.git
```

### 2. Criar e ativar o ambiente virtual (venv)

Usem sempre um ambiente virtual, para que todos tenham as mesmas versões das bibliotecas.

```bash
python -m venv venv
```

Ativar:
- Linux/macOS: `source venv/bin/activate`
- Windows (PowerShell): `venv\Scripts\Activate.ps1`

Quando ativo, o terminal mostra `(venv)` no início da linha.

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

Se instalarem um pacote novo, atualizem o arquivo e avisem o grupo:

```bash
pip freeze > requirements.txt
```

### 4. Configurar as credenciais

Cada integrante usa o **seu** usuário e a **sua** senha do MySQL local.

1. Copiem o modelo:
   ```bash
   cp .streamlit/secrets.toml.example .streamlit/secrets.toml
   ```
2. Editem `.streamlit/secrets.toml` com seus dados (host, porta, usuário, senha e banco `Olimpiadas`).

> **Nunca façam commit do `secrets.toml`.** Ele está no `.gitignore`. Se a senha for enviada ao GitHub por engano, apagar o arquivo depois não basta: é preciso trocar a senha.

### 5. Criar a tabela de continentes (página Países)

A página **Países** usa uma tabela de apoio com o continente de cada NOC, que não existe no dataset original. Com o banco `Olimpiadas` já carregado, rode **uma vez**, a partir da raiz do projeto:

```bash
mysql --default-character-set=utf8mb4 -u SEU_USUARIO -p Olimpiadas -e "source sql/continentes.sql"
```

Se não aparecer nenhuma linha no final, todos os NOCs ficaram com continente. Se o script de carga (`TratamentoDados.sql`) for executado de novo, ele apaga o banco e este passo precisa ser repetido. Sem a tabela a aplicação não quebra: a página mostra um aviso e só o gráfico por continente fica de fora.

### 6. Rodar a aplicação

Sempre a partir da **raiz do projeto**:

```bash
streamlit run app.py
```

O app abre no navegador (normalmente em `http://localhost:8501`).

## Estrutura do projeto

```
projeto_olimpiadas/
├── app.py                    # Página inicial
├── db.py                     # Conexão com o banco e funções de consulta
├── requirements.txt          # Dependências do projeto
├── .gitignore
├── README.md
├── .streamlit/
│   ├── secrets.toml          # Credenciais reais (NÃO vai para o GitHub)
│   └── secrets.toml.example  # Modelo com valores fictícios (vai)
├── pages/
│   ├── 1_Edicoes.py          # Edições dos Jogos
│   ├── 2_Paises.py           # Países
│   ├── 3_Esportes.py         # Esportes
│   └── 4_Atletas.py          # Atletas
└── sql/
    └── continentes.sql       # Tabela de apoio: continente de cada NOC (página Países)
```

### Como as partes funcionam

- **`app.py`**: página inicial, executada pelo comando `streamlit run`.
- **`pages/`**: o Streamlit transforma cada `.py` desta pasta em uma página do menu lateral. O número no início do nome define a ordem. O nome da pasta precisa ser exatamente `pages`.
- **`db.py`**: módulo comum, **não é uma página**, por isso fica fora de `pages/`. Concentra a conexão e as consultas SQL. As páginas o importam (`import db`) e chamam suas funções.
- **`.streamlit/`**: configurações do Streamlit. O Streamlit procura esta pasta no diretório de onde o comando é executado.

Fluxo: página → função em `db.py` → conexão MySQL → resultado em DataFrame → gráfico ou tabela.

## Páginas e consultas

| Página | Consultas | Responsável |
|---|---|---|
| Edições | 15 Edições com mais participantes que a média (barra com linha da média), 8 Distribuição de atletas por sexo por edição, (pizza por edição ou linha do tempo),ED cidades sede e edições que sediaram (página: onde foram os jogos) | <nome> |
| Países | 3 Países sem nenhuma medalha (lista com busca por nome / pizza por continente), 9 Rank de histórico de medalhas por país (barra horizontal top 10 com seletor de tipo de medalha) | <nome> |
| Medalhas | 1 Quadro de medalhas por país em 1 edição (tabela com seletor de ano e estação), EC Medalhas de um país ao longo dos anos (gráfico de linha decrescente) | <nome> |
| Atletas | 16 Atletas que competiram por mais de 1 país (tabela com trajetória dos países / mapa com os países que mais ocorreram), 13 Atletas com medalha em mais de 1 esporte (tabela, filtro por país),EB Idade mínima, média e máxima por esporte (barra com min/max marcados / gráfico de box plot),EA Busca de atleta por nome, perfil e histórico (busca por nome no histórico) | <nome> |

## Convenções do grupo

- **SQL em um só lugar:** todas as consultas ficam em `db.py`. Não escrever SQL dentro das páginas.
- **Parâmetros pelo driver:** valores vindos do usuário são enviados com marcadores (`%s`), nunca por concatenação de texto nem por `SET @variavel`.
- **Países pelo código NOC:** o usuário vê o nome, mas a consulta recebe o código de 3 letras (`BRA`, `USA`).
- **Estação:** usar os valores exatamente como estão no banco (`'Inverno'` e `'Verão'`).
- **Cache:** consultas sem parâmetro e listas de seletores usam `st.cache_data`.
- **Nomes de arquivos:** sem espaços nem acentos (`Edicoes`, não `Edições`).
- **Git:** cada integrante trabalha na sua página, em branch própria, para evitar conflitos. Antes de começar, `git pull`.

## Problemas comuns

| Erro | Causa provável |
|---|---|
| `ModuleNotFoundError` | venv não ativado, ou comando executado fora da raiz do projeto |
| `ModuleNotFoundError: mysql` | o pacote do pip é `mysql-connector-python`, o import é `mysql.connector` |
| Segredos não encontrados | `.streamlit/secrets.toml` não existe ou está em outra pasta |
| `Access denied` | usuário ou senha incorretos no `secrets.toml` |
| `Can't connect to MySQL server` | serviço do MySQL não está rodando |
| `Unknown database` | o banco `Olimpiadas` não foi carregado na sua máquina |
| Resultados estranhos em medalhas | banco carregado com o script antigo: recarreguem com a versão atual |
| Página não aparece no menu | pasta não se chama `pages` ou não está ao lado do `app.py` |
| Erro em função de janela | MySQL anterior à versão 8.0 |
| Aviso "Tabela de continentes não encontrada" na página Países | falta rodar o passo 5 (`sql/continentes.sql`) |
| `Table 'Olimpiadas.Continente' doesn't exist` | mesma causa |

## Documentação útil

- [Streamlit](https://docs.streamlit.io): ver `st.secrets`, `st.cache_data`, multipage apps
- [mysql-connector-python](https://dev.mysql.com/doc/connector-python/en/)
- [pandas](https://pandas.pydata.org/docs/)
