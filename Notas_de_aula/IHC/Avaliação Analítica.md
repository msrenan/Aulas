## DECIDE
Framerowk para a aplicação de avaliações de usabilidade.
- **D**eterminar os objetivos que a avaliação deve tratar
- **E**xplorar perguntas específicas que devem ser respondidas
- **C**hoose (Escolher) o paradigma e as técnicas de avaliação que poderão responder às perguntas elaboradas no item anterior
- **I**dentificar questões práticas que precisam ser tratadas
- **D**ecidir como lidar com questões éticas
- **E**valuate (Avaliar), interpretar e apresentar os dados.

![[Pasted image 20261130101152.png]]

![[Pasted image 20261130101207.png]]

![[Pasted image 20261130101219.png]]

# Avaliação Heurística
Método de inspeção que visa identificar problemas de usabilidade conforme um conjunto de heurísticas. Proposto por Jacob Nielsen e Rolf Molich em 1990. Exige de 3 a 5 avaliadores e pode ser aplicada em especificações em papel, protótipos executáveis ou no sistema final.![[Pasted image 20261130101347.png]]

## As 10 Heurísticas de Nielsen
1. **Visibilidade do Estado do Sistema**
2. **Correspondência entre o sistema e o mundo real**
3. **Controle e liberdade do usuário**
4. **Consistência e padronização**
5. **Prevenção de erros**
6. **Ajuda aos usuários para reconhecer, diagnosticar e se recuperar de erros**
7. **Reconhecimento ao invés de memorização**
8. **Flexibilidade e eficiência de uso**
9. **Design estético e minimalista**
10. **Ajuda e documentação**

### 1. Visibilidade do Estado so Sistema
Os usuários são informados sobre o progresso do sistema com a resposta apropriada, dentro de um tempo aceitável? 

> O sistema deve deixar os usuários informados sobre o que está acontecendo através de mensagens ou elementos de interface, como barras de progresso.

### 2. Correspondência entre o sistema e o mundo real
O sistema usa conceitos e linguagem familiares aos usuários ao invés de termos técnicos? O sistema usa convenções do mundo real e mostra as informações de maneira natural e numa ordem lógica?

> O sistema deve falar a linguagem **do usuário**, com palavras, frases e conceitos familiares ao usuário, ao invés de termos orientados ao sistema.

### 3. Controle e liberdade do usuário
Os usuários podem fazer o que querem quando desejam? E também não devem fazer o que não podem (desabilitar)?

> Usuários frequentemente escolhem funções do sistema por tentativa e erro, então a interface deve deixar as saídas claramente marcadas ou dar suporte à desfazer ou refazer.

### 4. Consistência e Padronização
Os elementos de design como os objetos e ações tem o mesmo significado ou efeito em situações diferentes?

> A interface não deve ter palavras, situações ou ações diferentes significando a mesma coisa

### 5. Prevenção de erros
Usuários cometeriam erros que não cometeriam em interfaces melhores?

> Preocupação com o projeto do sistema para que erros de interação não ocorram. Exemplo: Indicação clara do formato do dado esperado, e. g. Cel (DDD XXXXX-XXXX)

### 6. Ajuda aos usuários para reconhecer, diagnosticar e se recuperar de erros
As mensagens de erro são expressas em linguagem "plena"? Elas descrevem o problema exatamente e sugerem uma solução?

> Mensagens de erro devem ser expressas descrevendo o problema, sugerindo soluções e sem linguagem técnica. **Contra**-exemplo: Erro 404

### 7. Reconhecimento ao invés de memorização
Os elementos do projeto como objetos, ações e opções estão visíveis? O usuário é forçado a lembrar informações de uma parte para a outra do sistema?

> A interface deve ter os seus elementos de interface visíveis. O usuáio não deve ter que se lembrar de informações de uma parte para outra das interfaces do software.

### 8. Flexibilidade e eficiência de uso
Os métodos das tarefas são eficientes e os usuários podem customizar ações frequentes ou atalhos?

> Aceleradores ou atalhos devem estar presentes na interface para aumentar a velocidade de execução da tarefa para um usuário experiente.

### 9. Design estético e minimalista
Os diálogos contém informações irrelevantes ou raramente utilizadas?

> Informações extras irrelevantes diminuem a visbiliidade das informações importantes.

### 10. Ajuda e documentação
Uma ajuda apropriada é fornecida, e essa informação é fácil de ser encontrada e focada na tarefa do usuário?

> A informação da ajuda deves er **fácil de encontrar e útil**


![[Pasted image 20261130102456.png]]

## Escala de Severidade
- Utilizada para alocação de recursos para correção dos problemas
- Definida em termos de:
	- Frequência - Comum ou Raro?
	- Impacto - Fácil ou Difícil para o usuário se recuperar?
	- Persistência - Ocorre apenas uma vez e os usuários sabem como lidar?
	- Impacto no mercado
- Cada conjunto de avaliadores pode definir sua escala.

**Escala recomendada por Nielsen:**
1. Problema cosmético/superficial - Precisa ser corrigido somente se houver tempo diponível e sobrando.
2. Problema de usabilidade pequeno - esse problema possui uma baixa severidade para ser solucionado.
3. Problema de usabilidade grande - é importante solucionar o problema, alta prioridade
4. Catástrofe de usabilidade - Imperativo solucionar esse problema antes que o produto seja liberado para comercialização