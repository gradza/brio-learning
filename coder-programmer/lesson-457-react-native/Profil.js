import {View,Text,FlatList} from 'react-native';
export default function Profil({aktivitas}){
 return (<View><Text>Profil</Text>
 <FlatList data={aktivitas} keyExtractor={(x,i)=>String(i)}
  renderItem={({item})=><View><Text>{item}</Text></View>}/></View>);
}
