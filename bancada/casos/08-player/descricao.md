Mudança: estado do player de áudio das aulas (`Player`).

O que deve fazer:
- `tocar` só funciona com faixas; `pausar` só pausa se estiver tocando.
- `ajustar_volume(v)`: o volume fica sempre entre 0 e 100 (valor fora disso é limitado: 150 vira 100, -5 vira 0). Volume acima de 0 tira o mudo.
- `alternar_mudo`: liga o mudo (volume 0) e, ao desligar, **volta exatamente ao volume que estava antes** do mudo.
- `proxima`: vai para a faixa seguinte. Na última faixa, com `repetir=False`, **não volta para a primeira**: fica na última e o estado vira "parado". Com `repetir=True`, volta para a primeira.
