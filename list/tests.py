from unittest.mock import Mock, patch

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from list.forms import TeamForm
from list.models import TeamMember


# Create data like it comes from html form
def teamData(pokemonIds):
    return {
        "name": "Test team",
        "ownerName": "Test player",
        **{
            f"pokemon{position}": pokemonId
            for position, pokemonId in enumerate(pokemonIds, start=1)
        },
    }


class TeamFormUnitTests(SimpleTestCase):
    # Mocks the Pokémon query to return the given list of imported Pokémon
    def setImportedPokemon(self, pokemonIds):
        pokemonQuery = patch("list.forms.Pokemon.objects.filter")
        pokemonFilter = pokemonQuery.start()
        self.addCleanup(pokemonQuery.stop)
        (
            pokemonFilter.return_value
            .exclude.return_value
            .values_list.return_value
        ) = pokemonIds

    # Normal case: five distinct imported Pokémon make the form valid
    def testAcceptsFiveImportedPokemon(self):
        # Arrange
        self.setImportedPokemon([1, 2, 3, 4, 5])
        form = TeamForm(data=teamData([1, 2, 3, 4, 5]))

        # Act
        isValid = form.is_valid()

        # Assert
        self.assertTrue(isValid, form.errors)

    # Limit case: the smallest and largest allowed Pokédex numbers are valid
    def testAcceptsPokedexBoundaryNumbers(self):
        # Arrange
        self.setImportedPokemon([1, 2, 3, 250, 251])
        form = TeamForm(data=teamData([1, 2, 3, 250, 251]))

        # Act
        isValid = form.is_valid()

        # Assert
        self.assertTrue(isValid, form.errors)

    # Error case: the form rejects a Pokémon selected in two positions
    def testRejectsDuplicatePokemon(self):
        # Arrange
        self.setImportedPokemon([1, 2, 3])
        form = TeamForm(data=teamData([1, 1, 2, 3, 3]))

        # Act
        isValid = form.is_valid()

        # Assert
        self.assertFalse(isValid)
        self.assertIn("pokemon1", form.errors)
        self.assertIn("pokemon2", form.errors)

    # Error case: the form rejects a valid number of a not imported Pokémon
    def testRejectsPokemonThatHasNotBeenImported(self):
        # Arrange
        self.setImportedPokemon([1, 2, 3, 4])
        form = TeamForm(data=teamData([1, 2, 3, 4, 5]))

        # Act
        isValid = form.is_valid()

        # Assert
        self.assertFalse(isValid)
        self.assertIn("pokemon5", form.errors)


class TeamMemberCleanUnitTests(SimpleTestCase):
    # Mocks the two database checks using the candidate and optional existing member.
    def setTeamMembersQuery(self, candidateMember, existingMember=None):
        teamMembersQuery = patch("list.models.TeamMember.objects.filter")
        teamMembersFilter = teamMembersQuery.start()
        self.addCleanup(teamMembersQuery.stop)

        pokemonAlreadyUsed = False
        positionAlreadyUsed = False
        if (
            existingMember is not None
            and existingMember.team_id == candidateMember.team_id
        ):
            pokemonAlreadyUsed = (
                existingMember.pokemon_id == candidateMember.pokemon_id
            )
            positionAlreadyUsed = (
                existingMember.position == candidateMember.position
            )

        teamMembersFilter.return_value.filter.side_effect = [
            Mock(exists=Mock(return_value=pokemonAlreadyUsed)),
            Mock(exists=Mock(return_value=positionAlreadyUsed)),
        ]

    # Normal case: an available Pokémon and position pass model validation
    def testAcceptsMemberWithAvailablePokemonAndPosition(self):
        # Arrange
        member = TeamMember(team_id=7, pokemon_id=25, position=1)
        self.setTeamMembersQuery(member)

        # Act
        validationResult = member.clean()

        # Assert
        self.assertIsNone(validationResult)

    # Limit case: a member without a team returns early without querying the database
    def testSkipsDatabaseValidationWhenMemberHasNoTeam(self):
        # Arrange
        member = TeamMember(pokemon_id=25, position=1)
        teamMembersQuery = patch("list.models.TeamMember.objects.filter")
        teamMembersFilter = teamMembersQuery.start()
        self.addCleanup(teamMembersQuery.stop)

        # Act
        member.clean()

        # Assert
        teamMembersFilter.assert_not_called()

    # Error case: model validation rejects a Pokémon already assigned to the team
    def testRejectsPokemonAlreadyInTeam(self):
        # Arrange
        existingMember = TeamMember(team_id=8, pokemon_id=20, position=1)
        member = TeamMember(team_id=8, pokemon_id=20, position=2)
        self.setTeamMembersQuery(member, existingMember)

        # Act
        with self.assertRaises(ValidationError) as error:
            member.clean()

        # Assert
        self.assertIn("pokemon", error.exception.message_dict)

    # Error case: model validation rejects a position already used by another member
    def testRejectsOccupiedTeamPosition(self):
        # Arrange
        existingMember = TeamMember(team_id=9, pokemon_id=20, position=1)
        member = TeamMember(team_id=9, pokemon_id=21, position=1)
        self.setTeamMembersQuery(member, existingMember)

        # Act
        with self.assertRaises(ValidationError) as error:
            member.clean()

        # Assert
        self.assertIn("position", error.exception.message_dict)
