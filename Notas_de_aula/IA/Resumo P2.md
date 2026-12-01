
---
# Sumário

---

# Aprendizado de Máquina Supervisionado

## Árvore de Decisão
![[Pasted image 20261201100752.png]]

- Estrutura de Árvore que resulta de um processo de aprendizado de máquina.
- Nós **internos**: atributos
- Nós folhas: **classes**

O conhecimento representado em uma árvore de decisão pode ser representado, de forma equivalente, por **regras:**

> Se Páis de Origem = EUA e Estrela = Sim Então Sucesso = V
> Se Páis de Origem = Europeu e Gênero = Comédia Então sucesso = V

A finalidade da árvore de decisão, assim como outros algorítmos, é classificar exemplos desconhecidos. A ideia para construir essa árvore de decisão é classificar o maior número de exemplos possível com a menor árvore possível.

### Algoritmo Indutor de Árvore de Decisão:
"**Particiona** recursivamente o **conjunto de treinamento** com base em um **atributo selecionado** até que os conjuntos obtidos com esse particionamento contenham dados de uma única classe."

- **Algoritmo ID<sub>3</sub>**
	- Proposto por Quinlan em 1980
	- Trabalha apenas com atributos nominais
	- Utiliza o ganho de informação como critério para selecionar os atributos
	- Não utiliza pós-poda
	- Não trata valores desconhecidos

Para conseguirmos executar este algoritmo, precisamos de dados de treinamento e dados de teste. No aprendizado de máquina supervisionado, o conjunto de dados é separado em conjunto de treinamento e conjunto de teste.

O conjunto de treinamento é um conjunto maior, que será utilizado para a construção e treinamento do modelo. O conjunto de teste, é um conjunto menor para os quais também conhecemos as classes mas não são vistos pelo modelo durante o treinamento, para que possamos testar o modelo ao fim do treinamento.

O primeiro passo  é selecionar um atributo para dividir o conjunto de dados de treinamento, esse atributo fica na Raíz da Árvore de decisão, e divide os dados de treinamento. O atributo a ser selecionado é o atributo que consegue fazer a melhor divisão ao agrupar elementos da mesma **classe** em sua totalidade ou, em um cenário não tão ótimo, em sua maioria! Para fazer essa seleção, a estatística possui medidas que permitem avaliar situações possíveis:
- Entropia: Medida de incerteza de uma variável randômica
- Ganho de informação: redução em entropia

O algoritmo ID3, é selecionado o atributo que oferece o maior ganho de informação. Para isso, calcula-se a entropia do conjunto de dados e depois calcula-se o ganho de informação de cada atribto e seleciona-se o que mais **reduz** a entropia.

### Exemplo do cálculo de Entropia
- **Conjunto de dados S com duas classes: Positivos e Negativos**

![[Pasted image 20261201102100.png]]

- H(S): Entropia dos dados de S

Para valores de entropia para conjuntos com duas classes:
- Próximos de 0: Entropia baixa, não há desordem nos dados.
- Próximos de 1: Entropia alta, há muita desordem na distribuição de classes.
	- Desordem de dados, nesse caso é entendido como um número muito semelhante de dados de cada classe, ex: 50/50

### Exemplo do cálculo de ganho de Informação
O ganho de informação de um atributo é a redução de entropia esperada com a escolha desse atributo.

> Ganho(Atributo) = H(S) - ERestante(Atributo)
- ERestante(atributo): Entropia restante depois de testar o atributo

A ideia é a seguinte:
- Escolhe um dos atritbutos que não é a classe.
- Cálculo a entropia do subconjunto de cada valor do atributo.
- O ERestante(atributo) = (valorA / Total do conjunto de treinamento) x Entropia(ValorA) + (ValorB / Total do conjunto de treinamento) x Entropia(ValorB)
- Ganho(Atributo) = H(S) - ERestante(atributo)
- "É a soma PONDERADA das entropias de cada valor do Atributo, em que os **pesos são as proporções dos valores possíveis sobre o total (ValorA/Total do conjunto de treinamento)**"

Após os cálculos, o atributo **com MAIOR ganho de informação** é selecionado como raíz da árvore.

> O processo é repetido para todos os filhos criados pelo nó anterior. Nesse caso, pega-se o filho da raíz correspondente ao valorA, por exemplo, e aplica-se a estatística para descobrir qual será o atributo que irá subdividir o grupo. Isso é feito até que os exemplos fiquem agrupados todos com a mesma classe.

Caso um nó tenha somente uma classe, o nó é imediatamente rotulado como um nó folha, da classe dominante.

### Teste após treinamento
Com a árvore de decisão pronta, exemplos de teste com classe **conhecida** são apresentados à árvore para testar o modelo aprendido. A ideia é testar o modelo para ver se ele possuí um desempenho bom o suficiente para testá-lo.

### Cálculo de Entropia para dados com mais que duas classes
O cálculo pode ser generalizado:
![[Pasted image 20261201105353.png]]


### Limitações ID3
- Trata apenas atributos categóricos (**não numéricos**)
- Utiliza ganho de informação, que não leva em conta o número de arestas do nó
- Não trata valores desconhecidos
- Não utiliza poda, para evitar superajuste

- **Algoritmo C4.5**
	- Melhorias em relação ao ID3
	- Trata valores categóricos e numéricos
	- Para atributos contínuos utiliza o teste simples com divisão binária
	- Trata valores desconhecidos
	- Utiliza razão de ganho para selecionar o atributo que melhor divide os exemplos
	- Apresenta um método de pós-poda.

### Algoritmo C4.5 - Razão de Ganho
Problema do ganho de informação
- Dá preferência a atributos com núymero grande de valores
- Pode selecionar atributos irrelevantes, que tem só um exemplo pra cada valor de atributo

**Solução:**
- Modificar o ganho de informação para reduzir a tendência de favorecer atributos com muitas ramificações.

### Algoritmo C4.5 - Métodos de poda
- Arestas ou subárvores da árvore de decisão podem representar ruídos erros ou exemplos específicos.
- Esse problema é chamado de **superajuste (overfitting)**
- Significa que a árvore induzida está excessivamente ajustada ao conjunto de dados de treinamento e não aprendeu um conhecimento genérico
- A capacidade da árvore de classificar exemplos desconhecidos fica reduzida
- É um fenômeno geral, podendo ocorrer em qualquer método de aprendizado.

---

# Aprendizado de Máquina Não-supervisionado
- Não existe o atributo de classe.

### Agrupamento (clustering)
A ideia é agrupar objetos em clusters (grupos) de modo que objetos pertencentes a um mesmo cluster são **mais similares** entre si de acordo com alguma **medida de similaridade** pré-definida, enquanto que objetos pertencentes a clusters diferentes tem similaridade menor.


A representação padrão do agrupamento é um gráfico de dispersão

![[Pasted image 20261201111303.png]]

- Questões fundamentais para agrupamento:
	- O que é similaridade?
	- Como escolher uma medida de similaridade?
	- Qual é o número ideal de grupos
	- Como escolher um algoritmo de agrupamento?
	- Como validar e interpretar o resultado de um agrupamento?

## Algoritmo de Agrupamento K-means
Usa o Erro quadrático.

1. Sorteiam se k centroides iniciais.
2. Calcula-se a distância dos centroides aos outros elementos.
3. Elementos são agrupados ao centroide com menor distância.
4. Calcula-se a média de todos os elementos de cada grupo
5. Essa média vira o centroide.
6. Repete-se 2
7. Se elementos mudarem de grupo, repete-se 3, 4, 5 e 6.
8. Senão, a execução termina (houve convergência nos agrupamentos.)

