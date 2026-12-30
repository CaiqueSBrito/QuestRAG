"""Deterministic synthetic regulations. Every institution covers the same topics with different values."""

INSTITUTIONS = ("Aurora", "Boreal", "Cedro", "Delta", "Esmeralda", "Falésia", "Girassol", "Horizonte", "Ipê", "Jangada")

# topic, page text, values by institution
TOPICS = (
    ("Trancamento de matrícula", "O estudante pode solicitar o trancamento da matrícula a partir do segundo período letivo. O pedido é feito no portal acadêmico e deve ser protocolado em até {} dias corridos após o início das aulas. O vínculo com a instituição permanece ativo, mas o tempo de afastamento conta para o prazo máximo do curso.", (15, 20, 25, 30, 35, 40, 45, 50, 55, 60)),
    ("Frequência mínima", "A aprovação exige aproveitamento e assiduidade. Será reprovado por faltas quem não comparecer a pelo menos {} por cento das aulas ministradas em cada disciplina. Compromissos profissionais não justificam ausência, exceto nos casos previstos em lei.", (70, 71, 72, 73, 74, 75, 76, 77, 78, 80)),
    ("Segunda chamada", "Quem perder uma avaliação presencial poderá requerer nova oportunidade mediante documento comprobatório. O requerimento será apresentado à secretaria em até {} horas após a realização da prova original. A coordenação decide e informa a nova data pelo portal.", (24, 36, 48, 60, 72, 84, 96, 108, 120, 144)),
    ("Empréstimo de livros", "Estudantes de graduação podem retirar obras do acervo geral mediante apresentação da carteira institucional. Cada exemplar permanece com o usuário por no máximo {} dias, com uma renovação se não houver reserva. Obras de referência são de consulta local.", (5, 6, 7, 8, 9, 10, 12, 14, 16, 18)),
    ("Multa da biblioteca", "A devolução fora da data combinada gera cobrança automática no cadastro do usuário. O valor devido é de {} centavos por exemplar a cada dia útil de demora. Enquanto houver débito, novas retiradas ficam suspensas.", (50, 60, 70, 80, 90, 110, 120, 130, 140, 150)),
    ("Auxílio estudantil", "O programa apoia estudantes em situação de vulnerabilidade socioeconômica selecionados por edital. O benefício mensal corresponde a {} reais e é depositado na conta do próprio titular. A renovação depende de matrícula ativa e atualização cadastral.", (310, 340, 370, 420, 450, 480, 520, 560, 610, 650)),
    ("Estágio obrigatório", "O estágio integra o projeto pedagógico e exige plano de atividades assinado pelas partes. Para integralizar o componente, o estudante deve cumprir no mínimo {} horas supervisionadas. O relatório final é avaliado pelo professor orientador.", (160, 180, 200, 220, 240, 260, 280, 300, 320, 360)),
    ("Trabalho de conclusão", "O trabalho é desenvolvido individualmente e apresentado em sessão pública. A banca dispõe do texto com antecedência de {} dias em relação à defesa. A versão corrigida segue para o repositório institucional.", (8, 11, 13, 17, 19, 21, 23, 26, 28, 31)),
    ("Colação de grau", "A colação é ato oficial e obrigatório para a emissão do diploma. A cerimônia coletiva ocorre em até {} dias após o encerramento do semestre letivo. Pedidos de antecipação são analisados individualmente pela reitoria.", (32, 33, 34, 37, 38, 39, 41, 42, 43, 44)),
    ("Transferência externa", "Candidatos vindos de outras faculdades participam de processo seletivo conforme vagas remanescentes. É necessário ter concluído ao menos {} créditos no curso de origem. O histórico oficial e as ementas instruem a análise de equivalência.", (22, 27, 29, 46, 47, 49, 51, 52, 53, 54)),
    ("Uso dos laboratórios", "Os laboratórios de informática atendem aulas e projetos autorizados. Fora do horário de aula, cada pessoa pode reservar uma estação por até {} minutos consecutivos. Alimentos e instalação de programas sem autorização são proibidos.", (65, 85, 95, 100, 105, 115, 125, 135, 145, 155)),
    ("Revisão de nota", "O estudante que discordar do resultado de uma avaliação pode pedir revisão fundamentada. O recurso deve ser aberto em até {} dias úteis após a divulgação do resultado. Uma comissão de dois docentes emite parecer definitivo.", (1, 2, 3, 4, 56, 57, 58, 59, 61, 62)),
)


def documents() -> dict[str, list[str]]:
    return {
        f"universidade-{name.lower()}.pdf": [
            f"Universidade {name}\nRegulamento acadêmico\nArt. {page}. {topic}\n{text.format(values[column])}"
            for page, (topic, text, values) in enumerate(TOPICS, 1)
        ]
        for column, name in enumerate(INSTITUTIONS)
    }
